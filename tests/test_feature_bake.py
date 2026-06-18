"""Feature intent and chat tests."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.feature_intents import is_feature_intent, is_feature_prefix, parse_feature_idea
from src.integrations.graphify_chat import try_handle_fast_chat


class FeatureIntentTests(unittest.TestCase):
    def test_natural_language_idea(self) -> None:
        idea, explicit = parse_feature_idea("I want to add offline downloads for mobile subscribers")
        self.assertFalse(explicit)
        self.assertIn("offline", idea.lower())
        self.assertTrue(is_feature_intent("I want to add offline downloads for mobile subscribers"))

    def test_prefix_still_works(self) -> None:
        idea, explicit = parse_feature_idea("feature: family sharing plan")
        self.assertTrue(explicit)
        self.assertEqual(idea, "family sharing plan")

    def test_consult_not_feature(self) -> None:
        self.assertFalse(is_feature_intent("what should we prioritize for mobile roadmap"))


class FeatureChatTests(unittest.TestCase):
    @patch("src.integrations.feature_chat.bake_feature")
    def test_natural_language_routes(self, mock_bake) -> None:
        mock_bake.return_value = {
            "reply": "# Feature: Offline\n\n## PRD",
            "title": "Offline",
            "vault_path": "References/Business/Features/offline.md",
            "query_result": {"documents": []},
        }
        result = try_handle_fast_chat(
            "I want to add offline download for subscribers on mobile",
        )
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.route, "feature_bake")

    @patch("src.integrations.consult_chat.handle_consult_turn")
    def test_consult_tab_mode(self, mock_consult) -> None:
        from src.integrations.chat_types import FastChatResult
        from src.integrations.unified_chat import handle_dashboard_chat

        mock_consult.return_value = FastChatResult(reply="Advice", agent="consult", route="consult_synth")
        result = handle_dashboard_chat("mobile vs TV?", mode="consult")
        mock_consult.assert_called_once()
        self.assertEqual(result.route, "consult_synth")


if __name__ == "__main__":
    unittest.main()
