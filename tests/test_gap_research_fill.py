"""Claude gap fill for feature bake."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.gap_research_fill import (
    append_gap_analysis,
    strip_llm_gap_sections,
)


class GapResearchFillTests(unittest.TestCase):
    def test_strip_llm_gap_plan(self) -> None:
        body = "# Feature: X\n\n## Gap-filling research plan\n- do stuff\n\n## Jira-ready\n"
        out = strip_llm_gap_sections(body)
        self.assertNotIn("Gap-filling research plan", out)
        self.assertIn("Jira-ready", out)

    @patch("src.integrations.gap_research_fill.fill_feature_gaps_with_claude")
    def test_append_uses_claude_when_available(self, mock_fill) -> None:
        mock_fill.return_value = "## Gap analysis (Clio · Claude)\n\n### UX & content strategy\nFilled."
        out = append_gap_analysis("Shorts like Reels", "# Feature: Shorts\n\nBody\n")
        self.assertIn("Gap analysis (Clio · Claude)", out)
        self.assertIn("UX & content strategy", out)
        mock_fill.assert_called_once()

    @patch("src.integrations.gap_research_fill.get_settings")
    @patch("src.integrations.gap_research_fill.fill_feature_gaps_with_claude")
    def test_append_falls_back_on_claude_error(self, mock_fill, mock_settings) -> None:
        from src.integrations.claude_code import ClaudeCodeError

        mock_settings.return_value.clio_gap_fill_claude = True
        mock_fill.side_effect = ClaudeCodeError("down")
        out = append_gap_analysis("Shorts", "# Feature: Shorts\n\nBody\n")
        self.assertIn("Suggested actions to close gaps", out)


if __name__ == "__main__":
    unittest.main()
