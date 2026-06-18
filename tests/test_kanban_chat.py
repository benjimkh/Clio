"""Kanban chat fast-path parsing."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.kanban_chat import try_handle_kanban_chat


class KanbanChatTests(unittest.TestCase):
    def test_non_kanban_returns_none(self) -> None:
        self.assertIsNone(try_handle_kanban_chat("sync docs"))

    @patch("src.integrations.kanban_chat.list_tasks", return_value=[])
    def test_list(self, _list: object) -> None:
        r = try_handle_kanban_chat("kanban list")
        self.assertIsNotNone(r)
        assert r is not None
        self.assertIn("pipeline", r.reply.lower())

    def test_create_refused(self) -> None:
        r = try_handle_kanban_chat("kanban create: My test task")
        self.assertIsNotNone(r)
        assert r is not None
        self.assertEqual(r.route, "info")
        self.assertIn("pipeline-only", r.reply.lower())

    @patch("src.integrations.kanban_chat.complete_tasks", return_value={"completed": ["t_x"]})
    def test_done(self, _done: object) -> None:
        r = try_handle_kanban_chat("kanban done t_x")
        self.assertIsNotNone(r)
        assert r is not None
        self.assertIn("t_x", r.reply)


if __name__ == "__main__":
    unittest.main()
