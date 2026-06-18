"""Consult fast path wiring."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.chat_types import FastChatResult
from src.integrations.graphify_chat import try_handle_fast_chat


class ConsultChatTests(unittest.TestCase):
    @patch("src.integrations.consult_chat.handle_consult_message")
    def test_consult_prefix_routes(self, mock_handle) -> None:
        mock_handle.return_value = (
            FastChatResult(
                reply="**Recommendation**\nPrioritize mobile.",
                agent="consult",
                route="consult_synth",
                synthesized=True,
            ),
            "sid-consult",
        )
        result = try_handle_fast_chat("consult: what should we prioritize for mobile?")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.route, "consult_synth")
        self.assertEqual(result.agent, "consult")
        mock_handle.assert_called_once()

    @patch("src.integrations.consult_chat.handle_consult_message")
    def test_strategic_auto_detect(self, mock_handle) -> None:
        mock_handle.return_value = (
            FastChatResult(reply="Advisory answer", agent="consult", route="consult_synth"),
            "sid2",
        )
        result = try_handle_fast_chat("recommend tradeoffs for TV vs mobile investment")
        self.assertIsNotNone(result)
        assert result is not None
        self.assertEqual(result.route, "consult_synth")


class ConsultFeatureRouteTests(unittest.TestCase):
    @patch("src.integrations.feature_bake.bake_feature")
    def test_consult_tab_feature_idea_bakes(self, mock_bake) -> None:
        from src.integrations.consult_chat import handle_consult_turn

        mock_bake.return_value = {
            "reply": "# Feature: Shorts\n\n## Executive summary\nProceed with phased MVP.",
            "query_result": {"documents": []},
        }
        msg = (
            "we are planning to add a new feature named Shorts, vertical reels with "
            "likes, comments, and episode lists like YouTube"
        )
        result = handle_consult_turn(msg, force=True)
        mock_bake.assert_called_once()
        _args, kwargs = mock_bake.call_args
        self.assertFalse(kwargs["write_vault"])
        self.assertTrue(kwargs["consult_preview"])
        self.assertEqual(result.route, "consult_feature_bake")
        self.assertIn("Shorts", result.reply)


if __name__ == "__main__":
    unittest.main()
