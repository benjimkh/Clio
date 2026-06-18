"""Convert pipeline — auto-translate + template review."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_convert_pipeline import run_convert_pipeline
from src.integrations.vault_convert_review import apply_clarifications, template_review_questions
from src.integrations.vault_convert_translate import needs_english_translation
from tests.fixtures.convert_docs import FARSI_MOBILE, READY_CASES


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

_PATCH_VAULT_MAP = patch(
    "src.integrations.vault_convert_planner.load_vault_map",
    return_value={"teams": TEAMS, "vault_team_root": "Filmnet"},
)
_PATCH_TEAMS = patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS)


class ConvertPipelineTests(unittest.TestCase):
    def test_needs_english_farsi(self) -> None:
        self.assertTrue(needs_english_translation("معماری"))

    def test_needs_english_skips_plain_english(self) -> None:
        self.assertFalse(needs_english_translation("# Player\n\nKMP architecture for Android."))

    @_PATCH_TEAMS
    @_PATCH_VAULT_MAP
    @patch(
        "src.integrations.vault_convert_pipeline.translate_if_needed",
        return_value={"text": "# Player architecture\n\nKMP layers.", "translated": True, "model": "qwen2.5-14b-instruct"},
    )
    @patch("src.integrations.vault_convert_pipeline.template_review_questions", return_value=[])
    def test_pipeline_auto_translate_then_plan(self, _rev: object, _tr: object, _vm: object, _t: object) -> None:
        out = run_convert_pipeline(FARSI_MOBILE)
        self.assertTrue(out["translated"])
        self.assertTrue(out.get("plan"))
        self.assertIn("Auto-translated", " ".join(out.get("hints") or []))

    @_PATCH_TEAMS
    @_PATCH_VAULT_MAP
    @patch(
        "src.integrations.vault_convert_pipeline.translate_if_needed",
        return_value={"text": READY_CASES[0][1], "translated": False},
    )
    @patch(
        "src.integrations.vault_convert_pipeline.template_review_questions",
        return_value=[
            {
                "id": "clarify_summary",
                "prompt": "Summary is empty",
                "type": "text",
                "section": "Summary",
                "kind": "template_gap",
            }
        ],
    )
    def test_pipeline_template_questions_block_ready(self, _rev: object, _tr: object, _vm: object, _t: object) -> None:
        out = run_convert_pipeline(READY_CASES[0][1])
        self.assertFalse(out["ready"])
        self.assertTrue(any(q["id"] == "clarify_summary" for q in out["questions"]))

    @_PATCH_TEAMS
    @_PATCH_VAULT_MAP
    @patch(
        "src.integrations.vault_convert_pipeline.translate_if_needed",
        return_value={"text": READY_CASES[0][1], "translated": False},
    )
    @patch("src.integrations.vault_convert_pipeline.template_review_questions", return_value=[])
    def test_pipeline_ready_when_no_questions(self, _rev: object, _tr: object, _vm: object, _t: object) -> None:
        out = run_convert_pipeline(READY_CASES[0][1])
        self.assertTrue(out["ready"])

    def test_apply_clarifications_inserts_section(self) -> None:
        body = "# Title\n\nBody text."
        questions = [{"id": "clarify_summary", "section": "Summary"}]
        out = apply_clarifications(body, {"clarify_summary": "Key points here."}, questions)
        self.assertIn("## Summary", out)
        self.assertIn("Key points here", out)


if __name__ == "__main__":
    unittest.main()
