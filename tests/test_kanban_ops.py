"""Pipeline-only kanban ops."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.kanban_ops import note_sync_kanban


class KanbanOpsTests(unittest.TestCase):
    @patch("src.integrations.kanban_ops.ensure_pipeline_task", return_value={"id": "t_new"})
    @patch("src.integrations.kanban_ops.complete_open_tasks_with_prefix", return_value=[])
    def test_note_sync_errors(self, _complete: object, _ensure: object) -> None:
        out = note_sync_kanban({"errors": ["repo missing: x"]})
        self.assertIn("t_new", out["created"])

    @patch("src.integrations.kanban_ops.complete_open_tasks_with_prefix", return_value=["t_x"])
    @patch("src.integrations.kanban_ops.ensure_pipeline_task")
    def test_note_sync_clears_on_success(self, ensure: object, complete: object) -> None:
        out = note_sync_kanban({"errors": [], "graphify": {"ok": True}})
        ensure.assert_not_called()
        self.assertTrue(out["completed"])


if __name__ == "__main__":
    unittest.main()
