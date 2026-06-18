"""Heavy tests — Convert tab planner, API, and vault write pipeline."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.dashboard.app import app
from src.integrations.vault_convert_planner import plan_vault_convert
from src.integrations.vault_native import write_vault_native
from tests.fixtures.convert_docs import (
    FARSI_MOBILE,
    FARSI_PURE,
    FARSI_WEEKLY,
    LONG_MOBILE,
    NEEDS_TEAM_CASES,
    READY_CASES,
)

TEAMS = [
    "Mobile",
    "Frontend",
    "Backend",
    "QA",
    "General",
    "Tech",
    "Infra",
    "DevOps",
    "Archive",
    "Weeklies",
]

_PATCH_TEAMS = patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)
_PATCH_VAULT_MAP = patch(
    "src.integrations.vault_convert_planner.load_vault_map",
    return_value={"teams": TEAMS, "vault_team_root": "Filmnet"},
)


def _plan(raw: str, **answers: str):
    with _PATCH_TEAMS, _PATCH_VAULT_MAP:
        return plan_vault_convert(raw, answers=answers or None)


class ConvertPlannerHeavyTests(unittest.TestCase):
    @_PATCH_TEAMS
    def test_too_short_rejected(self, _t: object) -> None:
        r = plan_vault_convert("hi")
        self.assertFalse(r["ready"])
        self.assertIsNone(r["plan"])
        self.assertIn("few lines", r["hints"][0].lower())

    @_PATCH_TEAMS
    def test_empty_string(self, _t: object) -> None:
        r = plan_vault_convert("   \n  ")
        self.assertFalse(r["ready"])
        self.assertIsNone(r["plan"])

    @_PATCH_TEAMS
    def test_ready_fixtures(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            for case_id, raw, expected in READY_CASES:
                with self.subTest(case=case_id):
                    r = plan_vault_convert(raw)
                    self.assertTrue(r["ready"], msg=f"{case_id}: questions={r.get('questions')}")
                    plan = r["plan"]
                    assert plan is not None
                    self.assertEqual(plan["team"], expected["team"])
                    if "topic" in expected:
                        self.assertEqual(plan["topic"], expected["topic"])
                    if "topic_contains" in expected:
                        self.assertIn(expected["topic_contains"], plan["topic"].lower())
                    if "title" in expected:
                        self.assertEqual(plan["title"], expected["title"])
                    if "template" in expected:
                        self.assertEqual(plan["template"], expected["template"])
                    template = plan.get("template", "mirror")
                    if template == "weekly" and plan["team"] == "Weeklies":
                        self.assertTrue(plan["vault_path"].startswith("Filmnet/Weeklies/"))
                    else:
                        self.assertEqual(plan["vault_path"].count("/"), 0)
                    self.assertGreater(len(plan["body"]), 0)

    @_PATCH_TEAMS
    def test_needs_team_fixtures(self, _t: object) -> None:
        for case_id, raw in NEEDS_TEAM_CASES:
            with self.subTest(case=case_id):
                r = plan_vault_convert(raw)
                self.assertFalse(r["ready"])
                self.assertTrue(any(q["id"] == "team" for q in r["questions"]))

    @_PATCH_TEAMS
    def test_clarification_unblocks(self, _t: object) -> None:
        raw = "# Notes\n\nGeneric meeting bullets."
        r1 = plan_vault_convert(raw)
        self.assertFalse(r1["ready"])
        r2 = plan_vault_convert(raw, answers={"team": "Infra"})
        self.assertTrue(r2["ready"])
        assert r2["plan"] is not None
        self.assertEqual(r2["plan"]["team"], "Infra")

    @_PATCH_TEAMS
    def test_title_answer(self, _t: object) -> None:
        raw = "# Draft\n\nSome content here for the vault."
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(raw, answers={"team": "General", "title": "Sprint retro"})
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["title"], "Sprint retro")

    @_PATCH_TEAMS
    def test_farsi_body_preserved_not_translated(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(FARSI_MOBILE)
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["title"], "معماری پلیر")
        self.assertIn("پلیر", r["plan"]["body"])
        self.assertIn("اندروید", r["plan"]["body"])
        # No translation — Persian stays Persian
        self.assertNotIn("architecture", r["plan"]["body"].lower())

    @_PATCH_TEAMS
    def test_farsi_mobile_team_keywords(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(FARSI_MOBILE)
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "Mobile")

    @_PATCH_TEAMS
    def test_farsi_filename_not_empty_note_md(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(FARSI_MOBILE)
        assert r["plan"] is not None
        filename = r["plan"]["vault_path"].split("/")[-1]
        self.assertNotEqual(filename, "note.md")
        self.assertTrue(filename.endswith(".md"))

    @_PATCH_TEAMS
    def test_farsi_pure_asks_team(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(FARSI_PURE)
        self.assertFalse(r["ready"])
        self.assertTrue(any(q["id"] == "team" for q in r["questions"]))

    @_PATCH_TEAMS
    def test_farsi_weekly_template(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(FARSI_WEEKLY)
        assert r["plan"] is not None
        self.assertIn(r["plan"]["team"], {"Weeklies", "Mobile"})
        if r["ready"]:
            self.assertIn(r["plan"]["template"], {"weekly", "mirror"})

    @_PATCH_TEAMS
    def test_farsi_e2e_write(self, _t: object) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (templates / "Filmnet mirrored note.md").write_text(
                "# {{title}}\n\n{{body}}\n",
                encoding="utf-8",
            )
            with _PATCH_VAULT_MAP:
                with patch("src.integrations.vault_native.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                        with patch("src.integrations.vault_native._register_manifest"):
                            r = plan_vault_convert(FARSI_MOBILE)
                            assert r["plan"] is not None
                            out = write_vault_native(
                                title=r["plan"]["title"],
                                body=r["plan"]["body"],
                                team=r["plan"]["team"],
                                topic=r["plan"]["topic"],
                                template=r["plan"]["template"],
                            )
                            text = (root / out["vault_path"]).read_text(encoding="utf-8")
                            self.assertIn("معماری پلیر", text)
                            self.assertIn("اندروید", text)

    @_PATCH_TEAMS
    def test_ambiguous_team_single_question(self, _t: object) -> None:
        raw = """# Architecture player notes

docs/architecture/player layering overview."""
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(raw)
        team_qs = [q for q in r["questions"] if q["id"] == "team"]
        self.assertLessEqual(len(team_qs), 1, "duplicate team prompts")

    @_PATCH_TEAMS
    def test_weekly_template_question_on_mobile(self, _t: object) -> None:
        raw = """# Team sync

Weekly standup notes for the player squad — KMP Android iOS."""
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(raw)
        # Strong mobile signal but weekly keywords → may ask template
        if not r["ready"]:
            self.assertTrue(any(q["id"] == "template" for q in r["questions"]))
            r2 = plan_vault_convert(raw, answers={"template": "mirror"})
            if any(q["id"] == "team" for q in r["questions"]):
                r2 = plan_vault_convert(raw, answers={"template": "mirror", "team": "Mobile"})
            self.assertTrue(r2["ready"])
        else:
            assert r["plan"] is not None
            self.assertIn(r["plan"]["team"], {"Mobile", "Weeklies"})

    @_PATCH_TEAMS
    def test_long_doc_performance(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(LONG_MOBILE)
        self.assertTrue(r["ready"])
        assert r["plan"] is not None
        self.assertEqual(r["plan"]["team"], "Mobile")

    @_PATCH_TEAMS
    def test_body_strips_frontmatter(self, _t: object) -> None:
        raw = "---\nteam: QA\ntopic: root\n---\n\n# Title\n\nBody only."
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(raw)
        assert r["plan"] is not None
        self.assertNotIn("---", r["plan"]["body"][:20])
        self.assertIn("Body only", r["plan"]["body"])

    @_PATCH_TEAMS
    def test_vault_path_filename_slug(self, _t: object) -> None:
        raw = "# Player: UI/UX (v2)\n\nKMP Android player notes."
        with _PATCH_VAULT_MAP:
            r = plan_vault_convert(raw)
        assert r["plan"] is not None
        self.assertTrue(r["plan"]["vault_path"].endswith(".md"))
        self.assertNotIn("/", r["plan"]["vault_path"].split("/")[-1].replace(".md", ""))


class ConvertApiHeavyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    @_PATCH_TEAMS
    @patch("src.integrations.vault_convert_review._llm_review_questions", return_value=[])
    def test_plan_endpoint_ready(self, _llm: object, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            resp = self.client.post(
                "/api/vault/convert/plan",
                json={"raw": LONG_MOBILE},
            )
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["ready"], data.get("questions"))
        self.assertEqual(data["plan"]["team"], "Mobile")

    @_PATCH_TEAMS
    @patch("src.integrations.vault_convert_review._llm_review_questions", return_value=[])
    def test_plan_endpoint_with_answers(self, _llm: object, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            resp = self.client.post(
                "/api/vault/convert/plan",
                json={
                    "raw": LONG_MOBILE.replace("player", "architecture standards"),
                    "answers": {"team": "Tech"},
                },
            )
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.json()["ready"])

    def test_plan_endpoint_empty(self) -> None:
        resp = self.client.post("/api/vault/convert/plan", json={"raw": ""})
        self.assertEqual(resp.status_code, 200)
        self.assertFalse(resp.json()["ready"])

    def test_write_endpoint_validation(self) -> None:
        resp = self.client.post("/api/vault/write", json={"title": "", "body": "x"})
        self.assertEqual(resp.status_code, 400)

    @patch("src.integrations.vault_convert_review._llm_review_questions", return_value=[])
    def test_plan_then_write_e2e(self, _llm: object) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (templates / "Filmnet mirrored note.md").write_text(
                "---\nteam: General\n---\n\n# {{title}}\n\n## Summary\n\n{{body}}\n",
                encoding="utf-8",
            )
            (templates / "Weekly digest.md").write_text(
                "---\nteam: Weeklies\n---\n\n# {{title}}\n\n{{body}}\n",
                encoding="utf-8",
            )
            raw = LONG_MOBILE

            with _PATCH_TEAMS, _PATCH_VAULT_MAP:
                with patch("src.integrations.vault_native.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                        with patch("src.integrations.vault_native._register_manifest"):
                            plan_resp = self.client.post(
                                "/api/vault/convert/plan",
                                json={"raw": raw},
                            )
                            self.assertEqual(plan_resp.status_code, 200)
                            plan_data = plan_resp.json()
                            self.assertTrue(plan_data["ready"], plan_data.get("questions"))
                            plan = plan_data["plan"]

                            write_resp = self.client.post(
                                "/api/vault/write",
                                json={
                                    "title": plan["title"],
                                    "body": plan["body"],
                                    "team": plan["team"],
                                    "topic": plan["topic"],
                                    "template": plan["template"],
                                },
                            )
                            self.assertEqual(write_resp.status_code, 200, write_resp.text)
                            out = write_resp.json()
                            dest = root / out["vault_path"]
                            self.assertTrue(dest.is_file())
                            text = dest.read_text(encoding="utf-8")
                            self.assertIn("Filmnet KMP", text)
                            self.assertIn("kotlin mobile", text)

    def test_write_duplicate_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            templates = root / "Templates"
            templates.mkdir()
            (templates / "Filmnet mirrored note.md").write_text(
                "# {{title}}\n\n{{body}}\n",
                encoding="utf-8",
            )
            with patch("src.integrations.vault_native.vault_root_path", return_value=root):
                with patch("src.integrations.vault_templates.vault_root_path", return_value=root):
                    with patch("src.integrations.vault_native._register_manifest"):
                        write_vault_native(
                            title="Dup",
                            body="First body content here.",
                            team="General",
                            topic="root",
                        )
                        resp = self.client.post(
                            "/api/vault/write",
                            json={
                                "title": "Dup",
                                "body": "Second body attempt.",
                                "team": "General",
                                "topic": "root",
                            },
                        )
                        self.assertEqual(resp.status_code, 400)


class ConvertPipelineSimulation(unittest.TestCase):
    """Simulate dashboard UX: plan → clarify → write for many docs."""

    @_PATCH_TEAMS
    def test_batch_ready_rate(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            ready = 0
            for case_id, raw, _ in READY_CASES:
                r = plan_vault_convert(raw)
                if r["ready"]:
                    ready += 1
                else:
                    self.fail(f"Expected ready for fixture {case_id}: {r['questions']}")
            self.assertEqual(ready, len(READY_CASES))

    @_PATCH_TEAMS
    def test_clarify_loop_all_needs_team(self, _t: object) -> None:
        with _PATCH_VAULT_MAP:
            for case_id, raw in NEEDS_TEAM_CASES:
                r = plan_vault_convert(raw)
                self.assertFalse(r["ready"])
                team_q = next(q for q in r["questions"] if q["id"] == "team")
                pick = team_q["suggested"] or team_q["options"][0]
                r2 = plan_vault_convert(raw, answers={"team": pick})
                self.assertTrue(r2["ready"], f"{case_id} still blocked: {r2['questions']}")


if __name__ == "__main__":
    unittest.main()
