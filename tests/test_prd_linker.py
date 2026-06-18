"""PRD frontmatter linker."""

from __future__ import annotations

import unittest

from src.integrations.business_vault import build_business_note
from src.integrations.prd_linker import suggest_prd_link_metadata


class PrdLinkerTests(unittest.TestCase):
    def test_suggests_backend_repos_and_surfaces(self) -> None:
        baked = """
### Affected surfaces
- Camila and Indra MVP
- `neptune/subscriptions`
- `filmnet-vod/watchstat`
"""
        meta = suggest_prd_link_metadata("Shorts on Camila", baked, query_result={"documents": []})
        self.assertIn("neptune/subscriptions", meta["backend_repos"])
        self.assertIn("Camila", meta["surfaces"])
        self.assertIn("Indra", meta["surfaces"])

    def test_competitor_refs_from_retrieval(self) -> None:
        meta = suggest_prd_link_metadata(
            "Shorts like reels",
            "# Feature: Shorts",
            query_result={
                "documents": [{"vault_path": "References/Business/Competitor-Gap-Analysis.md"}]
            },
        )
        self.assertIn("[[Competitor-Gap-Analysis]]", meta["competitor_refs"])

    def test_build_business_note_metadata_lists(self) -> None:
        note = build_business_note(
            "# Feature: X",
            title="Feature: X",
            metadata_lists={
                "backend_repos": ["neptune/subscriptions"],
                "surfaces": ["Camila"],
            },
        )
        self.assertIn("backend_repos:\n  - neptune/subscriptions", note)
        self.assertIn("surfaces:\n  - Camila", note)


if __name__ == "__main__":
    unittest.main()
