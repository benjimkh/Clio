"""Iris fleet dispatch worker on Clio board."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from src.integrations.iris_dispatch_worker import process_iris_dispatches


class IrisDispatchWorkerTests(unittest.TestCase):
    @patch("forge_iris_dispatch.runner.run_dispatch_worker")
    def test_process_delegates_to_runner(self, run: object) -> None:
        run.return_value = {"found": ["t1"], "completed": ["t1"]}
        with patch.dict("os.environ", {"IRIS_DISPATCH_PROCESS_ENABLED": "true"}):
            stats = process_iris_dispatches()
        self.assertEqual(stats["completed"], ["t1"])
        run.assert_called_once()

    @patch("forge_iris_dispatch.runner.run_dispatch_worker")
    def test_disabled_via_env(self, run: object) -> None:
        run.return_value = {"enabled": False, "found": [], "completed": []}
        with patch.dict("os.environ", {"IRIS_DISPATCH_PROCESS_ENABLED": "false"}):
            stats = process_iris_dispatches()
        self.assertFalse(stats["enabled"])
        self.assertFalse(run.call_args.kwargs.get("enabled"))


if __name__ == "__main__":
    unittest.main()
