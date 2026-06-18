"""Kanban per-product board + team assignee filter."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.hermes_kanban import (
    BOARD_SLUG,
    PROFILE_SLUG,
    filter_team_tasks,
    get_team_assignees,
    is_team_task,
    list_tasks,
)


class ClioKanbanTests(unittest.TestCase):
    def test_team_assignees_from_agents_tab(self) -> None:
        team = get_team_assignees()
        self.assertIn("clio", team)
        self.assertIn("sync", team)
        self.assertIn("graphify", team)
        self.assertNotIn("hermes", team)
        self.assertNotIn("athena", team)

    def test_excludes_other_profiles(self) -> None:
        self.assertFalse(is_team_task({"assignee": "athena", "id": "t_1"}))

    def test_includes_sub_agents(self) -> None:
        self.assertTrue(is_team_task({"assignee": "sync", "id": "t_1"}))
        self.assertTrue(is_team_task({"assignee": "graphify", "id": "t_2"}))

    @patch("src.integrations.hermes_kanban.ensure_product_board")
    @patch("src.integrations.hermes_kanban._run_kanban")
    def test_list_uses_product_board(self, mock_run: object, _board: object) -> None:
        import json

        mock_run.return_value = json.dumps(
            [
                {"id": "t_a", "assignee": "sync", "status": "ready", "title": "Sync"},
                {"id": "t_b", "assignee": "athena", "status": "done", "title": "Other"},
            ]
        )
        tasks = list_tasks()
        self.assertEqual([t["id"] for t in tasks], ["t_a"])
        args = mock_run.call_args[0]
        self.assertEqual(args[0], "list")
        self.assertEqual(BOARD_SLUG, PROFILE_SLUG)


if __name__ == "__main__":
    unittest.main()
