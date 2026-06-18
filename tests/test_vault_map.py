"""Vault path mapping."""

from __future__ import annotations

import unittest

from src.integrations.vault_map import iter_repo_doc_files, resolve_repo_path, resolve_vault_target


class VaultMapTests(unittest.TestCase):
    def test_qa_testing(self) -> None:
        repo = {
            "rules": [{"prefix": "docs/testing/", "team": "QA", "topic_from": "segment"}],
            "default": {"team": "Mobile", "topic_from": "segment"},
        }
        t = resolve_vault_target("docs/testing/PLAYER_TESTS.md", repo, "Filmnet")
        self.assertEqual(t.team, "QA")
        self.assertIn("Filmnet/QA/root/PLAYER_TESTS.md", t.vault_relative)

    def test_default_mobile(self) -> None:
        repo = {"rules": [], "default": {"team": "Mobile", "topic_from": "segment"}}
        t = resolve_vault_target("docs/player/README.md", repo, "Filmnet")
        self.assertEqual(t.team, "Mobile")
        self.assertIn("player", t.vault_relative)

    def test_filmnet_kb_vault_prefix(self) -> None:
        repo = {
            "vault_prefix": "References/Filmnet-KB",
            "vault_topic": "filmnet-kb",
            "rules": [{"prefix": "knowledge/company/", "team": "General"}],
            "default": {"team": "General"},
        }
        t = resolve_vault_target("knowledge/company/teams-organization.md", repo, "Filmnet")
        self.assertEqual(t.team, "General")
        self.assertEqual(
            t.vault_relative,
            "References/Filmnet-KB/knowledge/company/teams-organization.md",
        )

    def test_filmnet_kb_root_file(self) -> None:
        repo = {
            "vault_prefix": "References/Filmnet-KB",
            "default": {"team": "General"},
        }
        t = resolve_vault_target("architecture.md", repo, "Filmnet")
        self.assertEqual(t.vault_relative, "References/Filmnet-KB/architecture.md")

    def test_resolve_repo_path_anna_fallback(self) -> None:
        from src.config import PROJECT_ROOT

        anna = PROJECT_ROOT.parent / "Anna" / "knowledge" / "shared" / "filmnet-knowledge"
        if not anna.is_dir():
            self.skipTest("Anna filmnet-knowledge clone not present")
        path = resolve_repo_path({"id": "filmnet-knowledge", "path": ""})
        self.assertEqual(path, anna.resolve())

    def test_iter_repo_skips_git(self) -> None:
        from src.config import PROJECT_ROOT

        anna = PROJECT_ROOT.parent / "Anna" / "knowledge" / "shared" / "filmnet-knowledge"
        if not anna.is_dir():
            self.skipTest("Anna filmnet-knowledge clone not present")
        repo = {"watch_globs": ["**/*.md"]}
        files = iter_repo_doc_files(repo, repo_path=anna)
        self.assertTrue(files)
        self.assertTrue(all(".git" not in p.parts for p in files))


if __name__ == "__main__":
    unittest.main()
