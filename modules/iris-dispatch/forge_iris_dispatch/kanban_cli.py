"""Hermes kanban claim helper for fleet dispatch execution."""

from __future__ import annotations

import os
import subprocess

from forge_hermes_bridge import HermesCliError, resolve_hermes_bin


class KanbanClaimError(Exception):
    pass


def claim_task(
    profile_slug: str,
    board_slug: str,
    task_id: str,
    *,
    ttl: int = 900,
    timeout: int = 60,
) -> str:
    try:
        cli = resolve_hermes_bin()
    except HermesCliError as exc:
        raise KanbanClaimError(str(exc)) from exc

    proc = subprocess.run(
        [
            cli,
            "-p",
            profile_slug,
            "kanban",
            "--board",
            board_slug,
            "claim",
            task_id,
            "--ttl",
            str(ttl),
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, "HERMES_PROFILE": profile_slug},
    )
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if proc.returncode != 0:
        raise KanbanClaimError(stderr or stdout or f"claim exit {proc.returncode}")
    return stdout


def reclaim_task(
    profile_slug: str,
    board_slug: str,
    task_id: str,
    *,
    timeout: int = 30,
) -> str:
    try:
        cli = resolve_hermes_bin()
    except HermesCliError as exc:
        raise KanbanClaimError(str(exc)) from exc

    proc = subprocess.run(
        [
            cli,
            "-p",
            profile_slug,
            "kanban",
            "--board",
            board_slug,
            "reclaim",
            task_id,
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, "HERMES_PROFILE": profile_slug},
    )
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if proc.returncode != 0:
        raise KanbanClaimError(stderr or stdout or f"reclaim exit {proc.returncode}")
    return stdout


def archive_tasks(
    profile_slug: str,
    board_slug: str,
    *task_ids: str,
    timeout: int = 60,
) -> str:
    if not task_ids:
        return ""
    try:
        cli = resolve_hermes_bin()
    except HermesCliError as exc:
        raise KanbanClaimError(str(exc)) from exc

    proc = subprocess.run(
        [
            cli,
            "-p",
            profile_slug,
            "kanban",
            "--board",
            board_slug,
            "archive",
            *task_ids,
        ],
        capture_output=True,
        text=True,
        timeout=timeout,
        env={**os.environ, "HERMES_PROFILE": profile_slug},
    )
    stdout = (proc.stdout or "").strip()
    stderr = (proc.stderr or "").strip()
    if proc.returncode != 0:
        raise KanbanClaimError(stderr or stdout or f"archive exit {proc.returncode}")
    return stdout
