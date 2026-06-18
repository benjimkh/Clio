"""Sparse convert paste — template questions."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_convert_pipeline import run_convert_pipeline
from src.integrations.vault_convert_review import template_review_questions
from src.integrations.vault_convert_sparse import is_sparse_document, normalize_sparse_body, word_count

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

_PATCH = (
    patch("src.integrations.vault_convert_planner._teams", return_value=TEAMS),
    patch(
        "src.integrations.vault_convert_planner.load_vault_map",
        return_value={"teams": TEAMS, "vault_team_root": "Filmnet"},
    ),
)


class SparseConvertTests(unittest.TestCase):
    def test_one_line_persian_is_sparse(self) -> None:
        raw = "امروز با بالاخره فیچر لایو رو بردیم بالا"
        self.assertTrue(is_sparse_document(raw))

    def test_one_line_english_is_sparse(self) -> None:
        raw = "Shipped live feature today after two sprints."
        self.assertTrue(is_sparse_document(raw))

    def test_full_doc_not_sparse(self) -> None:
        raw = "# Player\n\n## Summary\n\n" + ("Detailed paragraph about KMP architecture. " * 25)
        self.assertFalse(is_sparse_document(raw))

    def test_normalize_one_liner_wraps_template(self) -> None:
        out = normalize_sparse_body("Shipped the live feature today.", "Live feature", "mirror")
        self.assertIn("## Summary", out)
        self.assertIn("Shipped the live feature today.", out)

        body = "# Live feature\n\nShipped today."
        out = normalize_sparse_body(body, "Live feature", "mirror")
        self.assertIn("## Summary", out)
        self.assertIn("Shipped today", out)

    @_PATCH[0]
    @_PATCH[1]
    @patch(
        "src.integrations.vault_convert_pipeline.translate_if_needed",
        return_value={"text": "Shipped the live feature today.", "translated": False},
    )
    @patch("src.integrations.vault_convert_review._llm_review_questions", return_value=[])
    def test_sparse_english_one_liner_ready_when_summary_filled(self, _llm: object, _tr: object, _vm: object, _t: object) -> None:
        out = run_convert_pipeline("Shipped the live feature today.")
        self.assertTrue(out["ready"])
        qids = {q["id"] for q in out.get("questions") or []}
        self.assertFalse(qids & {"clarify_details", "clarify_links"})

    @_PATCH[0]
    @_PATCH[1]
    @patch(
        "src.integrations.vault_convert_pipeline.translate_if_needed",
        return_value={"text": "# Live feature\n\n", "translated": False},
    )
    @patch("src.integrations.vault_convert_review._llm_review_questions", return_value=[])
    def test_sparse_heading_only_asks_summary(self, _llm: object, _tr: object, _vm: object, _t: object) -> None:
        out = run_convert_pipeline("# Live feature\n\n")
        self.assertFalse(out["ready"])
        qids = {q["id"] for q in out.get("questions") or []}
        self.assertIn("clarify_summary", qids)
        self.assertNotIn("clarify_details", qids)
        self.assertNotIn("clarify_links", qids)

    def test_template_review_sparse_mirror(self) -> None:
        plan = {
            "title": "Live feature",
            "template": "mirror",
            "body": "",
            "team": "Mobile",
            "topic": "player",
        }
        qs = template_review_questions(plan, sparse=True)
        self.assertEqual([q["id"] for q in qs if q["id"].startswith("clarify_")], ["clarify_summary"])


if __name__ == "__main__":
    unittest.main()
