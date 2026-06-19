"""Tests for graphify-augmented vault search."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.vault_search_hybrid import augment_with_graphify, graphify_search_enabled


class VaultSearchHybridTests(unittest.TestCase):
    def test_disabled_returns_keyword_only(self) -> None:
        base = {"query": "player", "count": 1, "results": [{"vault_path": "a.md", "score": 5}]}
        with patch.dict("os.environ", {"CLIO_VAULT_SEARCH_GRAPHIFY": "0"}):
            out = augment_with_graphify(base, "player", limit=10)
        self.assertEqual(out, base)

    def test_merges_graphify_documents(self) -> None:
        base = {
            "query": "player architecture",
            "count": 0,
            "results": [],
        }
        ranked = {
            "query_route": "hybrid_graphify",
            "query_sources": ["vault_search", "graphify"],
            "documents": [
                {
                    "vault_path": "Filmnet/Mobile/architecture/player.md",
                    "source_file": "Mobile/architecture/player.md",
                    "sections": [{"label": "Player layers", "location": "L12"}],
                    "rank_sources": ["graphify"],
                }
            ],
        }
        with patch("src.integrations.vault_search_hybrid.graphify_search_enabled", return_value=True):
            with patch(
                "src.integrations.graphify_bridge.is_available",
                return_value=True,
            ):
                with patch("src.integrations.query_ranker.collect_and_rank", return_value=ranked):
                    out = augment_with_graphify(base, "player architecture", limit=5)
        self.assertEqual(out["search_mode"], "hybrid")
        self.assertTrue(out["graphify_used"])
        self.assertEqual(len(out["results"]), 1)
        self.assertIn("graphify", out["results"][0]["rank_sources"])

    def test_graphify_enabled_by_default(self) -> None:
        with patch.dict("os.environ", {}, clear=False):
            self.assertTrue(graphify_search_enabled())

    def test_explicit_graphify_false_skips_even_when_env_on(self) -> None:
        base = {"query": "player", "count": 1, "results": [{"vault_path": "a.md", "score": 5}]}
        with patch.dict("os.environ", {"CLIO_VAULT_SEARCH_GRAPHIFY": "1"}):
            with patch("src.integrations.query_ranker.collect_and_rank") as mock_rank:
                out = augment_with_graphify(base, "player", limit=10, graphify=False)
        self.assertEqual(out, base)
        mock_rank.assert_not_called()


if __name__ == "__main__":
    unittest.main()
