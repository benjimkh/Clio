"""Competitor analysis append + learning vault."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.competitor_analysis import append_competitor_analysis


class CompetitorAnalysisTests(unittest.TestCase):
    @patch("src.integrations.competitor_analysis.persist_competitor_learning")
    @patch("src.integrations.competitor_analysis.analyze_competitors_for_feature")
    @patch("src.integrations.competitor_analysis.get_settings")
    def test_append_inserts_before_gap(self, mock_settings, mock_analyze, mock_persist) -> None:
        mock_settings.return_value.clio_competitor_analysis_claude = True
        mock_analyze.return_value = "## Competitive analysis (Clio · Claude)\n\nPeer table here."
        mock_persist.return_value = "References/Business/Learnings/competitor-shorts.md"
        body = "# PRD\n\n## Gap analysis\n\nThin gaps."
        out, meta = append_competitor_analysis("Shorts on Camila", body, slug="shorts")
        self.assertIn("Competitive analysis", out)
        self.assertIn("## Gap analysis", out)
        self.assertLess(out.index("Competitive analysis"), out.index("## Gap analysis"))
        self.assertEqual(meta["source"], "claude")
        self.assertIn("learning_vault_path", meta)

    @patch("src.integrations.competitor_analysis.get_settings")
    def test_disabled_uses_local(self, mock_settings) -> None:
        mock_settings.return_value.clio_competitor_analysis_claude = False
        with patch("src.integrations.competitor_intel.local_competitor_analysis") as mock_local:
            mock_local.return_value = "## Competitive analysis (local)\n\nFrom intel cache."
            body = "# PRD\n"
            out, meta = append_competitor_analysis("Shorts", body, slug="shorts")
            self.assertIn("Competitive analysis (local)", out)
            self.assertEqual(meta["source"], "local_llm")


if __name__ == "__main__":
    unittest.main()
