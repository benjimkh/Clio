"""Competitor intel cache + vault rebuild parsing."""

from __future__ import annotations

import unittest

from src.integrations.competitor_intel import build_intel_index_md, parse_vault_rebuild_output


class CompetitorIntelTests(unittest.TestCase):
    def test_parse_delimited_output(self) -> None:
        raw = """---GAP---
## Summary
We lag on X.

---REC---
## Top recommendations
Do Y.

---INTEL_JSON---
{"competitors": [{"id": "filimo", "domain": "filimo.com", "capabilities": ["VOD"], "gaps_vs_filmnet": ["shorts"], "sources": ["https://filimo.com"]}], "parity_summary": "Behind on shorts", "top_gaps": ["short-form"], "verified_at": "2026-06-11"}
"""
        gap, rec, intel = parse_vault_rebuild_output(raw)
        self.assertIn("Summary", gap)
        self.assertIn("Top recommendations", rec)
        self.assertEqual(intel.get("top_gaps"), ["short-form"])

    def test_intel_index_md(self) -> None:
        md = build_intel_index_md(
            {
                "updated_at": "2026-06-11",
                "source": "claude",
                "parity_summary": "Test summary",
                "top_gaps": ["gap-a"],
                "competitors": [
                    {
                        "id": "filimo",
                        "name": "Filimo",
                        "domain": "filimo.com",
                        "capabilities": ["SVOD"],
                        "gaps_vs_filmnet": ["X"],
                        "sources": ["https://filimo.com"],
                    }
                ],
            }
        )
        self.assertIn("Competitor Intel Index", md)
        self.assertIn("Filimo", md)


if __name__ == "__main__":
    unittest.main()
