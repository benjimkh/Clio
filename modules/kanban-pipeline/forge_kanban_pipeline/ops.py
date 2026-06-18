"""Shared pipeline kanban task helpers — inject agent hermes_kanban callables."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

OPEN_STATUSES = frozenset({"triage", "todo", "scheduled", "ready", "running", "review", "blocked"})
DONE_STATUSES = frozenset({"done", "archived"})


def ensure_pipeline_task(
    title: str,
    *,
    list_tasks: Callable[..., list[dict[str, Any]]],
    create_task: Callable[..., dict[str, Any]],
    ensure_board: Callable[[], None],
    assignee: str | None = None,
    body: str = "",
    team_only: bool = True,
) -> dict[str, Any] | None:
    """Idempotent open task. Never raises — tier-1 jobs must not fail on kanban."""
    title = (title or "").strip()
    if not title:
        return None
    try:
        ensure_board()
        assignee_norm = (assignee or "").strip().lower()
        for task in list_tasks(team_only=team_only):
            if (task.get("title") or "").strip() != title:
                continue
            if str(task.get("status") or "").lower() in OPEN_STATUSES:
                return task
        return create_task(title, body=body.strip(), assignee=assignee_norm or "orchestrator")
    except Exception:
        return None


def complete_open_tasks_with_prefix(
    prefix: str,
    *,
    list_tasks: Callable[..., list[dict[str, Any]]],
    complete_tasks: Callable[..., dict[str, Any]],
    ensure_board: Callable[[], None],
    team_only: bool = True,
) -> list[str]:
    prefix = (prefix or "").strip()
    if not prefix:
        return []
    done_ids: list[str] = []
    try:
        ensure_board()
        for task in list_tasks(team_only=team_only):
            title = (task.get("title") or "").strip()
            status = str(task.get("status") or "").lower()
            tid = str(task.get("id") or "")
            if not tid or status in DONE_STATUSES:
                continue
            if title.startswith(prefix):
                complete_tasks(tid)
                done_ids.append(tid)
    except Exception:
        return []
    return done_ids
