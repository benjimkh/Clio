"""Archive stale done fleet-dispatch tasks on domain boards."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timedelta, timezone
from typing import Any

from forge_iris_dispatch.kanban_cli import KanbanClaimError, archive_tasks
from forge_iris_dispatch.markers import is_dispatch_work_task

DONE_ARCHIVE_STATUSES = frozenset({"done", "complete", "completed"})


def parse_kanban_timestamp(value: object) -> datetime | None:
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        ms = float(value) * 1000 if float(value) < 1e12 else float(value)
        dt = datetime.fromtimestamp(ms / 1000, tz=timezone.utc)
        return dt
    text = str(value).strip()
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None


def archive_stale_dispatch_tasks(
    tasks: list[dict[str, Any]],
    *,
    after_days: int = 7,
) -> dict[str, Any]:
    """Archive done fleet-dispatch cards older than after_days. Never raises."""
    if after_days <= 0:
        return {"checked": 0, "archived": [], "errors": [], "after_days": after_days}

    cutoff = datetime.now(timezone.utc) - timedelta(days=after_days)
    by_agent: dict[str, list[str]] = defaultdict(list)
    stats: dict[str, Any] = {
        "checked": 0,
        "candidates": [],
        "archived": [],
        "errors": [],
        "after_days": after_days,
    }

    for task in tasks:
        status = str(task.get("status") or "").lower()
        if status in {"archived"}:
            continue
        if status not in DONE_ARCHIVE_STATUSES:
            continue
        if not is_dispatch_work_task(task):
            continue
        stats["checked"] += 1
        completed = parse_kanban_timestamp(
            task.get("completed_at") or task.get("updated_at") or task.get("created_at")
        )
        if not completed or completed > cutoff:
            continue
        agent_id = str(task.get("agent_id") or task.get("board") or "")
        task_id = str(task.get("id") or "")
        if not agent_id or not task_id:
            continue
        by_agent[agent_id].append(task_id)
        stats["candidates"].append({"agent_id": agent_id, "id": task_id})

    for agent_id, task_ids in by_agent.items():
        try:
            archive_tasks(agent_id, agent_id, *task_ids)
            stats["archived"].extend(task_ids)
        except KanbanClaimError as exc:
            stats["errors"].append(f"{agent_id}: {exc}")

    return stats
