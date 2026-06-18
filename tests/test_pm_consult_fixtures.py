"""PM consult regression fixtures — routing and playbook gates."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.codebase_repo_query import is_codebase_feature_query, resolve_repo_from_question
from src.integrations.feature_clarify import assess_clarification
from src.integrations.product_kb_query import classify_product_kb_query
from src.integrations.query_chat import handle_query_message


class PmRoutingFixtures(unittest.TestCase):
    def test_repo_features_not_synth_path(self) -> None:
        self.assertTrue(is_codebase_feature_query("what features in neptune/subscriptions?"))

    @patch("src.integrations.codebase_repo_query.resolve_codebase_feature_turn")
    def test_handle_query_repo_features_route(self, mock_resolve) -> None:
        mock_resolve.return_value = (
            {
                "tier1_answer": "**neptune/subscriptions** — features:\n" + "\n".join(f"- f{i}" for i in range(6)),
                "query_route": "codebase_features",
                "documents": [],
                "summary": {},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
            },
            "answer",
            None,
        )
        with patch("src.integrations.query_chat.lookup_cached_answer", return_value=None):
            fast, _ = handle_query_message("features in neptune subscriptions")
        self.assertEqual(fast.route, "codebase_features")

    def test_iplocator_followup_after_subscriptions(self) -> None:
        history = [
            {"role": "user", "content": "features in neptune/subscriptions?"},
            {
                "role": "assistant",
                "content": "**neptune/subscriptions** — features and capabilities:\n\n### Summary",
            },
        ]
        self.assertTrue(is_codebase_feature_query("how abt ip locator?", history=history))
        repo = resolve_repo_from_question("how abt ip locator?", history=history)
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "filmnet-vod/iplocator")

    def test_admin_ownership_product_kb(self) -> None:
        self.assertEqual(
            classify_product_kb_query("how ownership is handled in admin panels?"),
            "admin_ownership",
        )

    def test_vague_shorts_triggers_clarify(self) -> None:
        idea = "add Shorts like YouTube with likes"
        out = assess_clarification(idea)
        self.assertIsNotNone(out)
        assert out is not None
        self.assertIn("Clarifications", out)

    def test_scoped_shorts_skips_clarify_heuristic(self) -> None:
        idea = (
            "Shorts on Camila + KMP: vertical catalog clips, watch-only, "
            "SVOD subscribers, v1 likes only — no user upload"
        )
        with patch("src.integrations.feature_clarify.get_settings") as mock_settings:
            mock_settings.return_value.clio_feature_clarify_claude = False
            out = assess_clarification(idea)
        self.assertIsNone(out)


if __name__ == "__main__":
    unittest.main()
