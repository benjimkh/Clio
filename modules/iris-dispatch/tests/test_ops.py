"""forge_iris_dispatch unit tests."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock

from forge_iris_dispatch.markers import is_dispatch_work_task, is_iris_dispatch_task
from forge_iris_dispatch.ops import build_execute_message, process_iris_dispatch_tasks


class IrisDispatchOpsTests(unittest.TestCase):
    def test_is_iris_dispatch_task(self) -> None:
        self.assertTrue(is_iris_dispatch_task({"title": "[Iris] Fix bug", "body": ""}))

    def test_legacy_smoke_dispatch_detected(self) -> None:
        self.assertTrue(
            is_dispatch_work_task(
                {
                    "title": "Smoke test EN dispatch",
                    "assignee": "greeter",
                    "status": "ready",
                    "body": None,
                }
            )
        )
        self.assertFalse(
            is_dispatch_work_task(
                {
                    "title": "Hourly sync: 2 errors",
                    "assignee": "orchestrator",
                    "status": "ready",
                }
            )
        )

    def test_process_claims_and_completes(self) -> None:
        tasks = [
            {
                "id": "t_iris",
                "title": "[Iris] Triage Sentry",
                "body": "source=iris:fleet_dispatch\niris_dispatch_id=d1",
                "assignee": "greeter",
                "status": "ready",
            },
            {
                "id": "t_other",
                "title": "Hourly sync: 1 error",
                "assignee": "orchestrator",
                "status": "ready",
            },
        ]
        claimed: list[str] = []
        completed: list[str] = []

        stats = process_iris_dispatch_tasks(
            profile_slug="athena",
            list_tasks=lambda: tasks,
            claim_task=lambda tid: claimed.append(tid),
            complete_tasks=lambda tid: completed.append(tid) or {"completed": [tid]},
            run_work=lambda _msg: MagicMock(reply="done"),
            max_tasks=2,
        )
        self.assertEqual(stats["found"], ["t_iris"])
        self.assertEqual(claimed, ["t_iris"])
        self.assertEqual(completed, ["t_iris"])

    def test_build_execute_message_includes_dispatch_id(self) -> None:
        msg = build_execute_message(
            {
                "id": "t1",
                "title": "[Iris] Doc sync",
                "body": "source=iris:fleet_dispatch\niris_dispatch_id=abc",
                "assignee": "greeter",
            },
            profile_slug="clio",
        )
        self.assertIn("abc", msg)
        self.assertIn("t1", msg)


if __name__ == "__main__":
    unittest.main()
