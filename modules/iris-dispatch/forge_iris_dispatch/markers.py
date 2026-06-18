"""Stable markers linking Iris fleet dispatches to domain kanban tasks."""

from __future__ import annotations

import re
from typing import Any

IRIS_DISPATCH_TITLE_PREFIX = "[Iris] "
IRIS_DISPATCH_SOURCE = "iris:fleet_dispatch"

_DISPATCH_ID_RE = re.compile(r"^iris_dispatch_id=(.+)$", re.M)
_WORKFLOW_ID_RE = re.compile(r"^workflow_id=(.+)$", re.M)
_SOURCE_RE = re.compile(r"^source=(.+)$", re.M)


def format_dispatch_title(title: str, *, prefix: bool = True) -> str:
    clean = (title or "").strip()
    if not clean:
        return IRIS_DISPATCH_TITLE_PREFIX.strip()
    if not prefix:
        return clean
    if clean.lower().startswith("[iris]"):
        return clean
    return f"{IRIS_DISPATCH_TITLE_PREFIX}{clean}"


def build_dispatch_body(
    *,
    dispatch_id: str | None = None,
    meta: dict[str, Any] | None = None,
) -> str:
    lines = [f"source={IRIS_DISPATCH_SOURCE}"]
    if dispatch_id:
        lines.append(f"iris_dispatch_id={dispatch_id}")
    meta = meta or {}
    workflow_id = str(meta.get("workflow_id") or "").strip()
    if workflow_id:
        lines.append(f"workflow_id={workflow_id}")
    reason = str(meta.get("reason") or "").strip()
    if reason:
        lines.append(f"reason={reason}")
    return "\n".join(lines)


def parse_iris_dispatch_body(body: str | None) -> dict[str, str]:
    text = (body or "").strip()
    if not text:
        return {}

    out: dict[str, str] = {}
    for line in text.splitlines():
        row = line.strip()
        if not row or "=" not in row:
            continue
        key, _, value = row.partition("=")
        key = key.strip().lower()
        value = value.strip()
        if key and value:
            out[key] = value

    for pattern, key in (
        (_DISPATCH_ID_RE, "iris_dispatch_id"),
        (_WORKFLOW_ID_RE, "workflow_id"),
        (_SOURCE_RE, "source"),
    ):
        match = pattern.search(text)
        if match and key not in out:
            out[key] = match.group(1).strip()

    return out


def is_iris_dispatch_task(task: dict[str, Any]) -> bool:
    title = str(task.get("title") or "")
    if title.lower().startswith("[iris]"):
        return True
    parsed = parse_iris_dispatch_body(str(task.get("body") or ""))
    return parsed.get("source") == IRIS_DISPATCH_SOURCE


PIPELINE_TITLE_PREFIXES = (
    "Hourly sync:",
    "Jira approvals:",
    "Sentry triage:",
    "Fleet poll:",
    "Fleet dispatch:",
    "HAL sync:",
    "Parity:",
    "HAL export stale",
    "Sync docs:",
    "Graphify rebuild",
    "Job scan:",
)

LEGACY_DISPATCH_ASSIGNEES = frozenset({"greeter", "orchestrator", "sync"})
LEGACY_DISPATCH_KEYWORDS = ("dispatch", "smoke", "fleet", "ticket", "triage", "assign")


def is_pipeline_task(task: dict[str, Any]) -> bool:
    title = str(task.get("title") or "").strip()
    return any(title.startswith(prefix) for prefix in PIPELINE_TITLE_PREFIXES)


def is_dispatch_work_task(task: dict[str, Any]) -> bool:
    """[Iris]-marked tasks plus legacy fleet dispatches (pre-marker smoke tests)."""
    if is_iris_dispatch_task(task):
        return True
    if is_pipeline_task(task):
        return False
    assignee = str(task.get("assignee") or "").lower()
    if assignee not in LEGACY_DISPATCH_ASSIGNEES:
        return False
    title_l = str(task.get("title") or "").lower()
    if any(keyword in title_l for keyword in LEGACY_DISPATCH_KEYWORDS):
        return True
    if str(task.get("created_by") or "").lower() == "user":
        return True
    return False
