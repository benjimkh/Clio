"""Backend repo registry tests."""

from __future__ import annotations

import unittest

from src.integrations.backend_repos import list_backend_repos


class BackendReposTests(unittest.TestCase):
    def test_seventeen_repos_configured(self) -> None:
        repos = list_backend_repos()
        self.assertEqual(len(repos), 17)
        ids = {r.id for r in repos}
        self.assertIn("scrat/scrat", ids)
        self.assertIn("neptune/edge-manager", ids)
        self.assertIn("filmnet-vod/filmnet.vod.subscription", ids)

    def test_repo_urls(self) -> None:
        repo = next(r for r in list_backend_repos() if r.id == "neptune/vast")
        self.assertIn("git.scratnet.com", repo.https_url)
        self.assertIn("neptune/vast", repo.https_url)

    def test_main_branch_override(self) -> None:
        repos = list_backend_repos()
        by_id = {r.id: r for r in repos}
        self.assertEqual(by_id["neptune/edge-manager"].scan_branch(), "main")
        self.assertEqual(by_id["neptune/subscriptions"].scan_branch(), "develop")


if __name__ == "__main__":
    unittest.main()
