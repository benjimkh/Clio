"""Unified dashboard chat — Gap 1."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.chat_types import FastChatResult
from src.integrations.unified_chat import handle_dashboard_chat, handle_hermes_turn


class UnifiedChatTests(unittest.TestCase):
    @patch("src.integrations.unified_chat.save_session")
    @patch("src.integrations.unified_chat.load_session", return_value=("sid1", {"turns": [], "last_entity": "farzan"}))
    @patch("src.integrations.unified_chat.run_hermes_chat")
    def test_hermes_turn_includes_session(self, mock_hermes, _load, _save) -> None:
        from forge_hermes_bridge import HermesChatResult

        mock_hermes.return_value = HermesChatResult(reply="Hello", session_id="h1")
        result = handle_hermes_turn("tell me more", session_id="sid1")
        self.assertEqual(result.session_id, "sid1")
        prompt = mock_hermes.call_args[0][0]
        self.assertIn("Last person discussed: farzan", prompt)

    @patch("src.integrations.unified_chat.handle_hermes_turn")
    @patch("src.integrations.unified_chat.try_handle_fast_chat", return_value=None)
    @patch("src.integrations.unified_chat.resolve_dashboard_chat_route", return_value="hermes")
    def test_dashboard_routes_general_to_hermes(self, _route, _fast, mock_hermes) -> None:
        mock_hermes.return_value = FastChatResult(reply="Hi", agent="hermes", route="hermes", session_id="s1")
        result = handle_dashboard_chat("what did we decide about releases last week?")
        self.assertEqual(result.agent, "hermes")
        mock_hermes.assert_called_once()

    @patch("src.integrations.unified_chat.try_handle_fast_chat")
    @patch("src.integrations.unified_chat.resolve_dashboard_chat_route", return_value="local")
    def test_query_intent_stays_on_fast_path(self, _route, mock_fast) -> None:
        mock_fast.return_value = FastChatResult(
            reply="Farzan leads engineering.",
            agent="synth",
            route="query_synth",
            synthesized=True,
            session_id="sid9",
        )
        result = handle_dashboard_chat("who is farzan?")
        self.assertTrue(result.synthesized)
        mock_fast.assert_called_once()


if __name__ == "__main__":
    unittest.main()
