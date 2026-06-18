"""Tests for remember: fast chat."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from forge_hermes_bridge import HermesChatResult

from src.integrations.remember_chat import try_handle_remember_chat


class RememberChatTests(unittest.TestCase):
    def test_not_remember(self) -> None:
        self.assertIsNone(try_handle_remember_chat("sync"))

    def test_empty_remember_usage(self) -> None:
        r = try_handle_remember_chat("remember:")
        assert r is not None
        self.assertEqual(r.route, "help")

    @patch("src.integrations.remember_chat.run_hermes_remember")
    def test_remember_colon(self, mock_remember: object) -> None:
        mock_remember.return_value = HermesChatResult(
            reply="Stored.",
            agent="memory",
            route="remember",
        )
        r = try_handle_remember_chat("remember: default QA docs to team QA")
        assert r is not None
        self.assertEqual(r.route, "remember")
        mock_remember.assert_called_once_with("default QA docs to team QA", timeout=120)

    @patch("src.integrations.remember_chat.run_hermes_remember")
    def test_remember_space(self, mock_remember: object) -> None:
        mock_remember.return_value = HermesChatResult(reply="ok", agent="memory", route="remember")
        r = try_handle_remember_chat("remember weekly digests include Mobile")
        assert r is not None
        self.assertEqual(r.agent, "memory")


if __name__ == "__main__":
    unittest.main()
