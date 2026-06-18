"""Hermes Kanban CLI bridge — per-product board + pipeline assignees only."""

from __future__ import annotations

import json
import os
import subprocess
from functools import lru_cache
from typing import Any

from forge_hermes_bridge import HermesCliError, resolve_hermes_bin

PROFILE_SLUG = "clio"
BOARD_SLUG = PROFILE_SLUG

# Fallback when Agents tab is unavailable.
_TEAM_FALLBACK = frozenset(
    {
        PROFILE_SLUG,
        "greeter",
        "orchestrator",
        "sync",
        "graphify",
        "kanban",
    }
)

GLOBAL_ASSIGNEES = frozenset({"hermes", "default", "jarvis"})
OTHER_PRODUCT_PROFILES = frozenset({"anna", "artemis", "athena", "clio", "metis", "forge-greeter"})


class KanbanError(Exception):
    pass


@lru_cache
def get_team_assignees() -> frozenset[str]:
    """Profile + dashboard sub-agents (Agents tab). Excludes Hermes shell."""
    try:
        from src.integrations.agent_status import get_agents_status

        agents = get_agents_status().get("agents") or []
        ids = {PROFILE_SLUG, "kanban"}
        for row in agents:
            aid = str(row.get("id") or "").strip().lower()
            if aid and aid != "hermes":
                ids.add(aid)
        return frozenset(ids)
    except Exception:
        return _TEAM_FALLBACK


def get_assignee_labels() -> dict[str, str]:
    try:
        from src.integrations.agent_status import get_agents_status

        labels = {PROFILE_SLUG: "Clio"}
        for row in get_agents_status().get("agents") or []:
            aid = str(row.get("id") or "").strip().lower()
            if aid:
                labels[aid] = str(row.get("name") or aid)
        labels.setdefault("kanban", "Kanban")
        return labels
    except Exception:
        return {a: a for a in get_team_assignees()}


def _run_kanban_raw(*args: str, timeout: int = 60) -> subprocess.CompletedProcess[str]:
    try:
        cli = resolve_hermes_bin()
    except HermesCliError as exc:
        raise KanbanError(str(exc)) from exc

    return subprocess.run(
        [cli, "-p", PROFILE_SLUG, "kanban", *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, "HERMES_PROFILE": PROFILE_SLUG},
    )


def _run_kanban(*args: str, timeout: int = 60, on_board: bool = True) -> str:
    cmd = (["--board", BOARD_SLUG, *args] if on_board else list(args))
    proc = _run_kanban_raw(*cmd, timeout=timeout)
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if proc.returncode != 0:
        raise KanbanError(stderr or stdout or f"kanban exit {proc.returncode}")
    return stdout


def ensure_product_board() -> None:
    """Each product gets an isolated kanban DB — not the shared default board."""
    proc = _run_kanban_raw("boards", "create", BOARD_SLUG, "--name", BOARD_SLUG.title())
    if proc.returncode == 0:
        return
    err = (proc.stderr or proc.stdout or "").lower()
    if "already exists" in err or "exists" in err:
        return
    raise KanbanError((proc.stderr or proc.stdout or "board create failed").strip())


def _parse_json(out: str) -> Any:
    try:
        return json.loads(out)
    except json.JSONDecodeError as exc:
        raise KanbanError(f"Invalid kanban JSON: {out[:200]}") from exc


def _normalize_assignee(value: object) -> str:
    return str(value or "").strip().lower()


def is_team_task(task: dict[str, Any]) -> bool:
    assignee = _normalize_assignee(task.get("assignee"))
    team = get_team_assignees()
    if assignee in GLOBAL_ASSIGNEES:
        return False
    if assignee in team:
        return True
    if assignee.startswith(f"{PROFILE_SLUG}-"):
        return True
    if assignee in OTHER_PRODUCT_PROFILES - {PROFILE_SLUG}:
        return False
    return False


def filter_team_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [t for t in tasks if is_team_task(t)]


def list_tasks(
    *,
    status: str | None = None,
    mine: bool = False,
    team_only: bool = True,
) -> list[dict[str, Any]]:
    ensure_product_board()
    args = ["list", "--json"]
    if status:
        args.extend(["--status", status])
    if mine:
        args.append("--mine")
    data = _parse_json(_run_kanban(*args))
    tasks = data if isinstance(data, list) else []
    return filter_team_tasks(tasks) if team_only else tasks


def show_task(task_id: str) -> dict[str, Any]:
    ensure_product_board()
    data = _parse_json(_run_kanban("show", task_id, "--json"))
    if isinstance(data, dict) and isinstance(data.get("task"), dict):
        return data["task"]
    return data if isinstance(data, dict) else {"id": task_id, "raw": data}


def create_task(
    title: str,
    *,
    body: str = "",
    assignee: str = PROFILE_SLUG,
) -> dict[str, Any]:
    ensure_product_board()
    assignee = _normalize_assignee(assignee) or PROFILE_SLUG
    if assignee not in get_team_assignees():
        assignee = PROFILE_SLUG
    args = ["create", title, "--assignee", assignee, "--json"]
    if body.strip():
        args.extend(["--body", body.strip()])
    data = _parse_json(_run_kanban(*args))
    return data if isinstance(data, dict) else {"title": title}


def complete_tasks(*task_ids: str) -> dict[str, Any]:
    if not task_ids:
        raise KanbanError("No task ids")
    ensure_product_board()
    _run_kanban("complete", *task_ids)
    return {"completed": list(task_ids)}


def board_stats() -> dict[str, Any]:
    tasks = list_tasks()
    by_status: dict[str, int] = {}
    for t in tasks:
        st = str(t.get("status") or "unknown")
        by_status[st] = by_status.get(st, 0) + 1
    team = sorted(get_team_assignees())
    labels = get_assignee_labels()
    return {
        "total": len(tasks),
        "by_status": by_status,
        "tasks": tasks,
        "profile": PROFILE_SLUG,
        "board": BOARD_SLUG,
        "team_assignees": team,
        "assignee_labels": {k: labels.get(k, k) for k in team},
    }
