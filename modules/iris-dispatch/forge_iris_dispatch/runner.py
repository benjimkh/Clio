"""One-call dispatch worker for domain agent cron hooks."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from forge_hermes_bridge import run_hermes_chat

from forge_iris_dispatch.kanban_cli import claim_task, reclaim_task as _reclaim_task
from forge_iris_dispatch.ops import process_iris_dispatch_tasks


def run_dispatch_worker(
    profile_slug: str,
    list_tasks: Callable[[], list[dict[str, Any]]],
    complete_tasks: Callable[..., dict[str, Any]],
    *,
    board_slug: str | None = None,
    enabled: bool = True,
    max_tasks: int = 3,
    work_timeout: int = 600,
) -> dict[str, Any]:
    board = board_slug or profile_slug

    def _run_work(message: str) -> Any:
        return run_hermes_chat(
            profile_slug,
            message,
            source="iris_dispatch",
            timeout=work_timeout,
        )

    return process_iris_dispatch_tasks(
        profile_slug=profile_slug,
        board_slug=board,
        list_tasks=list_tasks,
        claim_task=lambda task_id: claim_task(profile_slug, board, task_id),
        reclaim_task=lambda task_id: _reclaim_task(profile_slug, board, task_id),
        complete_tasks=complete_tasks,
        run_work=_run_work,
        enabled=enabled,
        max_tasks=max_tasks,
    )
