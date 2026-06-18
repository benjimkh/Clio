"""Codebase feature query — tier-1 repo feature lists."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.codebase_repo_query import (
    is_codebase_feature_query,
    resolve_repo_from_question,
    try_codebase_feature_result,
)
from src.integrations.markdown_sections import extract_markdown_section, readme_feature_excerpt
from src.integrations.query_chat import handle_query_message


SAMPLE_KB = """# Source Code Discovery: neptune/subscriptions

## Summary

Subscription, payment, voucher, and cinema online ticketing service.

## Confirmed From Code

## Confirmed gRPC capabilities

- validate discount/voucher codes
- list subscription plans
- create subscriptions
"""

SAMPLE_SCAN = """# Backend scan: neptune/subscriptions

## README excerpt

## Feature Titles

- Subscription management
- Subscription plans
- Discount policies
"""


class MarkdownSectionTests(unittest.TestCase):
    def test_extract_feature_titles(self) -> None:
        body = "# Title\n\n## Feature Titles\n\n- One\n- Two\n\n## Other\n\nx"
        section = extract_markdown_section(body, "Feature Titles")
        self.assertIn("One", section)
        self.assertNotIn("Other", section)

    def test_readme_feature_excerpt_prefers_feature_titles(self) -> None:
        readme = "# API\n\nIntro line.\n\n## Feature Titles\n\n- Alpha\n- Beta\n\n## Layers\n\nlong"
        excerpt = readme_feature_excerpt(readme)
        self.assertIn("Alpha", excerpt)
        self.assertIn("Feature Titles", excerpt)


class CodebaseRepoQueryTests(unittest.TestCase):
    def test_detects_repo_feature_question(self) -> None:
        self.assertTrue(
            is_codebase_feature_query("What features are in the neptune subscriptions repo?")
        )
        self.assertFalse(is_codebase_feature_query("who is farzan"))

    def test_spaced_repo_name_resolves(self) -> None:
        self.assertTrue(is_codebase_feature_query("how abt ip locator?"))
        repo = resolve_repo_from_question("how abt ip locator?")
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "filmnet-vod/iplocator")

    def test_casual_followup_resolves_unique_repo_names(self) -> None:
        self.assertTrue(is_codebase_feature_query("how abt iplocator?"))
        self.assertTrue(is_codebase_feature_query("what about payment?"))
        repo = resolve_repo_from_question("iplocator features")
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "filmnet-vod/iplocator")

    def test_followup_after_codebase_chat(self) -> None:
        history = [
            {"role": "user", "content": "features in neptune/subscriptions?"},
            {
                "role": "assistant",
                "content": "**neptune/subscriptions** — features and capabilities:\n\n- Plans",
            },
        ]
        self.assertTrue(is_codebase_feature_query("and watchstat?", history=history))
        repo = resolve_repo_from_question("and watchstat?", history=history)
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "filmnet-vod/watchstat")

    def test_pronoun_followup_resolves_last_repo(self) -> None:
        history = [
            {"role": "user", "content": "how abt ip locator?"},
            {
                "role": "assistant",
                "content": "**filmnet-vod/iplocator** — features and capabilities:\n\n### API Surface",
            },
        ]
        self.assertTrue(is_codebase_feature_query("what features does it have?", history=history))
        repo = resolve_repo_from_question("what features does it have?", history=history)
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "filmnet-vod/iplocator")

    def test_standalone_repo_discount_question(self) -> None:
        from src.integrations.codebase_repo_query import (
            is_codebase_topic_query,
            try_codebase_topic_result,
        )

        q = "how many type of discount code do we have in neptune subscriptions?"
        self.assertTrue(is_codebase_topic_query(q))
        result = try_codebase_topic_result(q)
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.get("query_route"), "codebase_topic")
        self.assertIn("Discount policies", result.get("tier1_answer") or "")

    def test_discount_followup_after_subscriptions(self) -> None:
        from src.integrations.codebase_repo_query import (
            is_codebase_topic_query,
            try_codebase_topic_result,
        )

        history = [
            {"role": "user", "content": "what features in neptune/subscriptions?"},
            {
                "role": "assistant",
                "content": "**neptune/subscriptions** — features and capabilities:\n\n### Feature Titles",
            },
        ]
        q = "how many types of discount code do we have?"
        self.assertTrue(is_codebase_topic_query(q, history=history))
        repo = resolve_repo_from_question(q, history=history)
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "neptune/subscriptions")

    def test_resolves_neptune_subscriptions(self) -> None:
        repo = resolve_repo_from_question("graph: neptune/subscriptions features")
        self.assertIsNotNone(repo)
        assert repo is not None
        self.assertEqual(repo.id, "neptune/subscriptions")

    @patch("src.integrations.codebase_repo_query._load_body")
    def test_tier1_answer_lists_features(self, mock_load) -> None:
        def _load(path: str) -> str:
            if "Filmnet-KB" in path:
                return SAMPLE_KB
            if "Business/Codebase" in path:
                return SAMPLE_SCAN
            return ""

        mock_load.side_effect = _load
        result = try_codebase_feature_result("What features does neptune/subscriptions have?")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertTrue(result.get("skip_synthesize"))
        answer = result.get("tier1_answer") or ""
        self.assertIn("Subscription management", answer)
        self.assertIn("validate discount/voucher codes", answer)

    @patch("src.integrations.codebase_repo_query.resolve_codebase_feature_turn")
    def test_handle_query_message_uses_tier1_answer(self, mock_resolve) -> None:
        reply = "**neptune/subscriptions** — features:\n\n" + "\n".join(
            f"- Capability {i}" for i in range(6)
        )
        mock_resolve.return_value = (
            {
                "tier1_answer": reply,
                "skip_synthesize": True,
                "headline": "neptune/subscriptions — features",
                "query_route": "codebase_features",
                "documents": [],
                "summary": {},
                "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
            },
            reply,
            None,
        )
        with patch("src.integrations.query_chat.lookup_cached_answer", return_value=None):
            fast, _ = handle_query_message("features in neptune subscriptions repo")
        self.assertIn("Capability 0", fast.reply)
        self.assertEqual(fast.route, "codebase_features")


if __name__ == "__main__":
    unittest.main()
