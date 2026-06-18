"""Chat routing for doc questions."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.chat_types import FastChatResult
from src.integrations.graphify_chat import try_handle_fast_chat


class GraphifyChatTests(unittest.TestCase):
    def test_natural_question_routes_to_graphify(self) -> None:
        sample = {
            "headline": "Found 2 sections in ARCH.md (BFS · depth 2)",
            "documents": [
                {
                    "source_file": "Tech/root/ARCH.md",
                    "vault_path": "Filmnet/Tech/root/ARCH.md",
                    "sections": [{"label": "Overview", "location": "L14"}],
                }
            ],
            "graph": {"edges": []},
        }
        with patch(
            "src.integrations.graphify_chat.handle_query_message",
            return_value=(
                FastChatResult(
                    reply="**Found** in `Filmnet/Tech/root/ARCH.md`\n- Overview — L14",
                    agent="graphify",
                    route="graphify",
                    query_result=sample,
                ),
                "test-session",
            ),
        ):
            r = try_handle_fast_chat("the technology ios team uses")
        self.assertIsNotNone(r)
        assert r is not None
        self.assertEqual(r.agent, "graphify")
        self.assertEqual(r.route, "graphify")
        self.assertIn("ARCH.md", r.reply)
        self.assertNotIn("NODE ", r.reply)

    def test_weather_refused(self) -> None:
        r = try_handle_fast_chat("what is the weather today")
        self.assertIsNotNone(r)
        assert r is not None
        self.assertEqual(r.route, "refused")

    def test_greeting_not_fast_path(self) -> None:
        r = try_handle_fast_chat("hello")
        self.assertIsNone(r)


if __name__ == "__main__":
    unittest.main()
