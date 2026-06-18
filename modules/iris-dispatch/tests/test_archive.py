"""Archive stale done fleet-dispatch kanban cards."""

from __future__ import annotations

import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

from forge_iris_dispatch.archive import archive_stale_dispatch_tasks, parse_kanban_timestamp


class ArchiveTimestampTests(unittest.TestCase):
    def test_parse_iso(self) -> None:
        dt = parse_kanban_timestamp("2024-01-15T10:00:00Z")
        self.assertIsNotNone(dt)
        self.assertEqual(dt.year, 2024)

    def test_parse_none(self) -> None:
        self.assertIsNone(parse_kanban_timestamp(None))


class ArchiveStaleDispatchTests(unittest.TestCase):
    def test_skips_recent_done(self) -> None:
        recent = datetime.now(timezone.utc).isoformat()
        tasks = [
            {
                "id": "t_new",
                "agent_id": "athena",
                "title": "[Iris] Fresh",
                "status": "done",
                "completed_at": recent,
            }
        ]
        stats = archive_stale_dispatch_tasks(tasks, after_days=7)
        self.assertEqual(stats["archived"], [])
        self.assertEqual(stats["checked"], 1)

    def test_archives_old_dispatch_tasks(self) -> None:
        old = (datetime.now(timezone.utc) - timedelta(days=10)).isoformat()
        tasks = [
            {
                "id": "t_old",
                "agent_id": "clio",
                "title": "[Iris] Old sync",
                "status": "done",
                "completed_at": old,
            },
            {
                "id": "t_pipe",
                "agent_id": "clio",
                "title": "Hourly sync: ok",
                "status": "done",
                "completed_at": old,
            },
        ]
        with patch("forge_iris_dispatch.archive.archive_tasks") as mock_archive:
            stats = archive_stale_dispatch_tasks(tasks, after_days=7)
        mock_archive.assert_called_once_with("clio", "clio", "t_old")
        self.assertEqual(stats["archived"], ["t_old"])

    def test_after_days_zero_disables(self) -> None:
        old = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
        tasks = [
            {
                "id": "t1",
                "agent_id": "athena",
                "title": "[Iris] X",
                "status": "done",
                "completed_at": old,
            }
        ]
        with patch("forge_iris_dispatch.archive.archive_tasks") as mock_archive:
            stats = archive_stale_dispatch_tasks(tasks, after_days=0)
        mock_archive.assert_not_called()
        self.assertEqual(stats["archived"], [])


if __name__ == "__main__":
    unittest.main()
