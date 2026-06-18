"""Clio pipeline kanban — sync / graphify / vault jobs only."""

from __future__ import annotations

from typing import Any

from forge_kanban_pipeline import complete_open_tasks_with_prefix, ensure_pipeline_task

from src.integrations.hermes_kanban import (
    complete_tasks,
    create_task,
    ensure_product_board,
    list_tasks,
)


def infer_pipeline_assignee(title: str) -> str:
    t = (title or "").strip().lower()
    if t.startswith("sync") or "sync docs" in t:
        return "sync"
    if t.startswith("graphify") or t.startswith("graph "):
        return "graphify"
    if t.startswith("vault") or t.startswith("mirror") or t.startswith("convert"):
        return "clio"
    return "clio"


def note_sync_kanban(overview: dict[str, Any]) -> dict[str, Any]:
    """Create or clear pipeline kanban tasks from a sync_overview payload."""
    out: dict[str, Any] = {"created": [], "completed": []}
    errors = overview.get("errors") or []
    graphify_error = overview.get("graphify_error")

    if errors:
        n = len(errors)
        title = f"Sync docs: {n} error{'s' if n != 1 else ''}"
        task = ensure_pipeline_task(
            title,
            list_tasks=list_tasks,
            create_task=create_task,
            ensure_board=ensure_product_board,
            assignee="sync",
            body="\n".join(str(e) for e in errors[:12]),
        )
        if task and task.get("id"):
            out["created"].append(str(task["id"]))
    else:
        out["completed"].extend(
            complete_open_tasks_with_prefix(
                "Sync docs:",
                list_tasks=list_tasks,
                complete_tasks=complete_tasks,
                ensure_board=ensure_product_board,
            )
        )

    if graphify_error:
        task = ensure_pipeline_task(
            "Graphify rebuild",
            list_tasks=list_tasks,
            create_task=create_task,
            ensure_board=ensure_product_board,
            assignee="graphify",
            body=str(graphify_error)[:2000],
        )
        if task and task.get("id"):
            out["created"].append(str(task["id"]))
    elif overview.get("graphify"):
        out["completed"].extend(
            complete_open_tasks_with_prefix(
                "Graphify rebuild",
                list_tasks=list_tasks,
                complete_tasks=complete_tasks,
                ensure_board=ensure_product_board,
            )
        )

    return out
