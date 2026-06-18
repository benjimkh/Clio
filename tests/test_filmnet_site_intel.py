"""Filmnet.ir site intel parse + consult snippet."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.filmnet_site_intel import parse_crawl_output, site_context_snippet
from src.integrations.filmnet_product_model import filmnet_ux_baseline_snippet


class FilmnetSiteIntelTests(unittest.TestCase):
    def test_parse_delimited_output(self) -> None:
        raw = """---UX---
## Summary
Home has hero and shelves.

---BUSINESS---
## Business model
SVOD packages visible.

---INTEL_JSON---
{"ux_patterns": ["home hero"], "monetization": ["SVOD"], "unknown": ["logged-in player"], "surfaces": [], "verified_at": "2026-06-11"}
"""
        ux, biz, intel = parse_crawl_output(raw)
        self.assertIn("Summary", ux)
        self.assertIn("Business model", biz)
        self.assertEqual(intel.get("ux_patterns"), ["home hero"])

    @patch("src.integrations.filmnet_site_intel.load_site_intel")
    @patch("src.integrations.filmnet_site_intel.read_business_notes")
    def test_site_context_snippet(self, mock_notes, mock_intel) -> None:
        mock_intel.return_value = {
            "updated_at": "2026-06-11",
            "source": "claude",
            "ux_patterns": ["packages page"],
            "monetization": ["subscription"],
        }
        mock_notes.return_value = []
        text = site_context_snippet(max_chars=2000)
        self.assertIn("packages page", text)

    @patch("src.integrations.filmnet_site_intel.site_context_snippet")
    @patch("src.integrations.filmnet_site_intel.has_site_intel")
    def test_baseline_prefers_site_scan(self, mock_has, mock_site) -> None:
        mock_has.return_value = True
        mock_site.return_value = "Crawled home nav and packages."
        text = filmnet_ux_baseline_snippet(max_chars=3000)
        self.assertIn("documented baseline", text)
        self.assertIn("Crawled home nav", text)


if __name__ == "__main__":
    unittest.main()
