"""Tests for required-only template gap questions."""

from __future__ import annotations

import unittest

from src.integrations.vault_templates import (
    section_is_empty,
    template_gap_questions,
    template_section_specs,
)


class TemplateGapQuestionsTests(unittest.TestCase):
    def test_mirror_only_summary_required(self) -> None:
        required = [s.heading for s in template_section_specs("mirror") if s.required]
        self.assertEqual(required, ["Summary"])

    def test_one_liner_fills_summary_no_questions(self) -> None:
        merged = "# Live feature\n\n## Summary\n\nShipped the live feature today.\n\n## Details\n\n## Links\n"
        qs = template_gap_questions("mirror", merged, {})
        self.assertEqual(qs, [])

    def test_empty_summary_asks_once(self) -> None:
        merged = "# Live feature\n\n## Summary\n\n## Details\n\n## Links\n"
        qs = template_gap_questions("mirror", merged, {})
        self.assertEqual([q["id"] for q in qs], ["clarify_summary"])
        self.assertTrue(qs[0].get("required"))

    def test_optional_sections_never_prompted(self) -> None:
        merged = "# Live feature\n\n## Summary\n\nDone.\n\n## Details\n\n## Links\n"
        qs = template_gap_questions("mirror", merged, {})
        self.assertEqual(qs, [])

    def test_answered_required_skips_question(self) -> None:
        merged = "# Live feature\n\n## Summary\n\n## Details\n\n## Links\n"
        qs = template_gap_questions("mirror", merged, {"clarify_summary": "About the live feature."})
        self.assertEqual(qs, [])

    def test_boilerplate_links_count_as_empty(self) -> None:
        merged = "## Links\n\n- [[README|Vault home]]\n- [[Categories/README|Categories]]\n"
        self.assertTrue(section_is_empty(merged, "Links"))


if __name__ == "__main__":
    unittest.main()
