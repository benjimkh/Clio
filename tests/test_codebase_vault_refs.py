"""Vault ↔ codebase reference links."""

from __future__ import annotations

import unittest

from src.config import vault_root_path
from src.integrations.backend_repos import list_backend_repos
from src.integrations.codebase_vault_refs import (
    codebase_reference_markdown,
    enrich_vault_scan_note,
    repo_from_vault_body,
    vault_scan_path,
)


class CodebaseVaultRefsTests(unittest.TestCase):
    def test_reference_markdown_includes_clone_and_analyze(self) -> None:
        repo = next(r for r in list_backend_repos() if r.id == "neptune/subscriptions")
        md = codebase_reference_markdown(
            repo,
            {"local_path": str(repo.local_path()), "cross_repo_refs": ["filmnet-vod/payment"]},
            branch="develop",
            commit="abc123",
        )
        self.assertIn("## Codebase reference", md)
        self.assertIn("neptune/subscriptions", md)
        self.assertIn("backend-analyze", md)
        self.assertIn("Local clone", md)

    def test_enrich_existing_scan_note(self) -> None:
        repo = next(r for r in list_backend_repos() if r.id == "neptune/subscriptions")
        out = enrich_vault_scan_note(repo)
        self.assertIsNotNone(out)
        from src.integrations.entity_query import _load_body
        from src.integrations.markdown_sections import extract_markdown_section

        body = _load_body(vault_scan_path(repo))
        full = (vault_root_path() / vault_scan_path(repo)).read_text(encoding="utf-8")
        self.assertIn("backend_repo_id: neptune/subscriptions", full)
        ref = extract_markdown_section(body or "", "Codebase reference")
        self.assertIn("Repo ID", ref)

    def test_repo_from_vault_body_frontmatter(self) -> None:
        body = "---\nbackend_repo_id: neptune/subscriptions\n---\n"
        repo = repo_from_vault_body(body)
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "neptune/subscriptions")


if __name__ == "__main__":
    unittest.main()
