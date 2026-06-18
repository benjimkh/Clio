"""Process [Iris] fleet dispatch tasks on the Clio kanban board."""

from __future__ import annotations

import os
from typing import Any

PROFILE_SLUG = "clio"


def process_iris_dispatches() -> dict[str, Any]:
    enabled = os.environ.get("IRIS_DISPATCH_PROCESS_ENABLED", "true").lower() not in (
        "0",
        "false",
        "no",
    )
    max_tasks = int(os.environ.get("IRIS_DISPATCH_MAX_TASKS", "2"))
    from forge_iris_dispatch.runner import run_dispatch_worker

    from src.integrations.hermes_kanban import complete_tasks, list_tasks

    return run_dispatch_worker(
        PROFILE_SLUG,
        lambda: list_tasks(team_only=False),
        complete_tasks,
        enabled=enabled,
        max_tasks=max_tasks,
    )
