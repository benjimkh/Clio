"""Claim, execute, and complete [Iris] fleet dispatch kanban tasks."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from forge_iris_dispatch.markers import is_dispatch_work_task, parse_iris_dispatch_body

PICK_STATUSES = frozenset({"ready", "todo", "triage", "scheduled"})
DEFAULT_ASSIGNEES = frozenset({"greeter", "orchestrator", "sync"})


def build_execute_message(task: dict[str, Any], *, profile_slug: str) -> str:
    parsed = parse_iris_dispatch_body(str(task.get("body") or ""))
    dispatch_id = parsed.get("iris_dispatch_id") or "—"
    task_id = str(task.get("id") or "")
    title = str(task.get("title") or "Untitled")
    assignee = str(task.get("assignee") or "greeter")
    body = str(task.get("body") or "").strip()
    extra = f"\n\nTask body:\n{body}" if body else ""
    return (
        f"[iris:fleet_dispatch] Execute kanban task `{task_id}` on **{profile_slug}** board.\n"
        f"Fleet dispatch id: `{dispatch_id}`\n"
        f"Assignee: **{assignee}**\n"
        f"**Title:** {title}\n\n"
        f"Triage and complete the work described. Use available skills/tools for this agent. "
        f"When finished, confirm the outcome briefly."
        f"{extra}"
    )


def process_iris_dispatch_tasks(
    *,
    profile_slug: str,
    board_slug: str | None = None,
    list_tasks: Callable[..., list[dict[str, Any]]],
    claim_task: Callable[[str], Any],
    complete_tasks: Callable[..., dict[str, Any]],
    reclaim_task: Callable[[str], Any] | None = None,
    run_work: Callable[[str], Any] | None = None,
    assignees: frozenset[str] | None = None,
    max_tasks: int = 3,
    enabled: bool = True,
) -> dict[str, Any]:
    """
    Claim ready [Iris] tasks, run assignee work (Hermes chat), mark done.
    Never raises — safe for tier-1 cron hooks that opt into dispatch execution.
    """
    board = board_slug or profile_slug
    allowed = assignees or DEFAULT_ASSIGNEES
    stats: dict[str, Any] = {
        "enabled": enabled,
        "profile": profile_slug,
        "found": [],
        "claimed": [],
        "completed": [],
        "skipped": [],
        "errors": [],
    }
    if not enabled:
        return stats

    try:
        tasks = list_tasks()
    except Exception as exc:
        stats["errors"].append(f"list: {exc}")
        return stats

    candidates: list[dict[str, Any]] = []
    for task in tasks:
        if not is_dispatch_work_task(task):
            continue
        status = str(task.get("status") or "").lower()
        if status not in PICK_STATUSES:
            continue
        assignee = str(task.get("assignee") or "").lower()
        if assignee not in allowed:
            stats["skipped"].append(
                {"id": task.get("id"), "reason": f"assignee:{assignee}"}
            )
            continue
        candidates.append(task)

    for task in candidates[: max(0, max_tasks)]:
        task_id = str(task.get("id") or "")
        if not task_id:
            continue
        stats["found"].append(task_id)
        try:
            claim_task(task_id)
            stats["claimed"].append(task_id)
            if run_work is not None:
                message = build_execute_message(task, profile_slug=profile_slug)
                result = run_work(message)
                reply = getattr(result, "reply", None) or str(result)
                stats.setdefault("replies", []).append(
                    {"id": task_id, "preview": str(reply)[:300]}
                )
            complete_tasks(task_id)
            stats["completed"].append(task_id)
        except Exception as exc:
            stats["errors"].append(f"{task_id}: {exc}")
            if reclaim_task is not None and task_id in stats["claimed"]:
                try:
                    reclaim_task(task_id)
                    stats.setdefault("reclaimed", []).append(task_id)
                except Exception as reclaim_exc:
                    stats["errors"].append(f"{task_id}: reclaim failed: {reclaim_exc}")

    return stats
