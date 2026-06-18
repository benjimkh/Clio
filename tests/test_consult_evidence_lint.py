"""Consult evidence lint — PRD citation barricade."""

from __future__ import annotations

import unittest

from src.integrations.consult_evidence_lint import apply_evidence_lint, lint_consult_evidence


SAMPLE_PRD = """# Feature: Shorts

### Current Filmnet UX (today)
Filmnet has home and detail pages but no vertical feed.

### Affected surfaces
- **Backend repos**:
  - `neptune/subscriptions`
  - `scrat/fake-repo`

### Competitive context
YouTube Shorts has vertical swipe feeds.
"""


class ConsultEvidenceLintTests(unittest.TestCase):
    def test_flags_unverified_backend_repo(self) -> None:
        corpus = "References/Filmnet-KB/product-KB/product-surfaces.md"
        result = lint_consult_evidence(
            SAMPLE_PRD,
            query_result={"documents": [{"vault_path": corpus}]},
            retrieval_context=corpus,
        )
        self.assertIn("scrat/fake-repo", result.unverified_repos)
        self.assertIn("_(unverified)_", result.patched_body)

    def test_ux_needs_discovery_without_site_learnings(self) -> None:
        result = lint_consult_evidence(
            SAMPLE_PRD,
            query_result={"documents": []},
            retrieval_context="generic architecture doc",
        )
        self.assertTrue(result.ux_needs_discovery)
        self.assertIn("Needs discovery", result.patched_body)

    def test_competitive_unverified_without_gap_vault(self) -> None:
        result = lint_consult_evidence(
            SAMPLE_PRD,
            query_result={"documents": [{"vault_path": "References/Filmnet-KB/product-KB/product-surfaces.md"}]},
            retrieval_context="product-surfaces",
        )
        self.assertTrue(result.competitive_unverified)
        self.assertIn("unverified", result.patched_body.lower())

    def test_known_repo_passes_with_retrieval(self) -> None:
        prd = "### Affected surfaces\n- `neptune/subscriptions`\n"
        result = lint_consult_evidence(prd, retrieval_context="neptune/subscriptions scan")
        self.assertEqual(result.unverified_repos, [])

    def test_apply_appends_footer(self) -> None:
        out, result = apply_evidence_lint(
            SAMPLE_PRD,
            query_result={"documents": []},
            retrieval_context="",
            append_footer=True,
        )
        self.assertTrue(result.warnings)
        self.assertIn("## Evidence lint", out)


if __name__ == "__main__":
    unittest.main()
