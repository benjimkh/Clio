"""Feature clarification gate."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.feature_clarify import (
    FeatureClarifyNeeded,
    assess_clarification,
    merge_clarified_idea,
    store_pending_clarify,
)


class FeatureClarifyTests(unittest.TestCase):
    def test_heuristic_clarify_for_vague_shorts(self) -> None:
        with patch("src.integrations.feature_clarify.get_settings") as mock_settings:
            mock_settings.return_value.clio_feature_clarify_claude = False
            out = assess_clarification("Shorts like YouTube reels with likes")
        self.assertIsNotNone(out)
        assert out is not None
        self.assertIn("Clarifications", out)

    def test_clear_enough_idea_skips_clarify(self) -> None:
        with patch("src.integrations.feature_clarify.get_settings") as mock_settings:
            mock_settings.return_value.clio_feature_clarify_claude = False
            idea = (
                "Shorts MVP on Camila + KMP: vertical catalog clips only, watch-only UX, "
                "SVOD subscribers, v1 likes only — no user upload, phase 2 comments"
            )
            out = assess_clarification(idea)
        self.assertIsNone(out)

    def test_merge_clarified_idea(self) -> None:
        session: dict = {}
        store_pending_clarify(
            session,
            idea="Shorts like reels",
            questions="Which surface?",
        )
        merged = merge_clarified_idea(session, "Camila + KMP, v1 watch-only")
        self.assertIn("Shorts like reels", merged or "")
        self.assertIn("Camila", merged or "")
        self.assertNotIn("pending_feature_clarify", session)

    def test_feature_clarify_needed_exception(self) -> None:
        exc = FeatureClarifyNeeded("## Clarifications needed\n\n1. Surface?", original_idea="Shorts")
        self.assertEqual(exc.original_idea, "Shorts")


if __name__ == "__main__":
    unittest.main()
