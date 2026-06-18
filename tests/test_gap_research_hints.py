"""Gap research hint tests."""

from __future__ import annotations

import unittest

from src.integrations.gap_research_hints import (
    build_gap_research_plan,
    format_gap_closing_actions,
    suggest_competitors,
)


class GapResearchHintsTests(unittest.TestCase):
    def test_shorts_prioritizes_aparat(self) -> None:
        idea = "Shorts vertical reels with likes and comments like YouTube"
        ranked = suggest_competitors(idea)
        ids = [c["id"] for c in ranked]
        self.assertIn("aparat", ids)
        self.assertNotIn("filmnet", ids)

    def test_closing_actions_cover_ux_monetization_timeline(self) -> None:
        text = format_gap_closing_actions("Filmnet Shorts vertical reels")
        self.assertIn("UX & content strategy", text)
        self.assertIn("Monetization", text)
        self.assertIn("Timeline & resource", text)
        self.assertIn("competitor-scan", text)


if __name__ == "__main__":
    unittest.main()
