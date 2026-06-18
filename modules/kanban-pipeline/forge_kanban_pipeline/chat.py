"""Pipeline-only kanban chat — list · show · done; no manual create."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

_LIST = re.compile(r"\b(?:kanban\s+list|list\s+kanban|show\s+kanban)\b", re.I)
_CREATE = re.compile(
    r"\bkanban\s+create[:\s]+(.+)$|^\s*create\s+kanban\s+task[:\s]+(.+)$",
    re.I | re.M,
)
_DONE = re.compile(r"\bkanban\s+(?:done|complete)\s+(t_[a-z0-9]+)\b", re.I)
_SHOW = re.compile(r"\bkanban\s+show\s+(t_[a-z0-9]+)\b", re.I)


@dataclass
class KanbanChatConfig:
    agent_label: str
    pipeline_refuse_message: str
    empty_list_message: str


@dataclass
class KanbanChatResult:
    reply: str
    agent: str = "kanban"
    route: str = "action"


def _format_list(tasks: list[dict[str, Any]], *, empty_message: str) -> str:
    if not tasks:
        return empty_message
    lines = [f"Kanban ({len(tasks)} pipeline tasks):"]
    for t in tasks[:20]:
        lines.append(
            f"• **{t.get('id')}** [{t.get('status')}] {t.get('title')} "
            f"(assignee: {t.get('assignee') or '—'})"
        )
    if len(tasks) > 20:
        lines.append("… and more — open **Kanban** tab")
    return "\n".join(lines)


def handle_kanban_chat(
    message: str,
    config: KanbanChatConfig,
    *,
    list_tasks: Callable[..., list[dict[str, Any]]],
    complete_tasks: Callable[..., dict[str, Any]],
    show_task: Callable[[str], dict[str, Any]],
    kanban_error_type: type[BaseException],
) -> KanbanChatResult | None:
    text = (message or "").strip()
    if not text or not re.search(r"\bkanban\b", text, re.I):
        return None

    try:
        if _LIST.search(text):
            return KanbanChatResult(reply=_format_list(list_tasks(), empty_message=config.empty_list_message))

        if _CREATE.search(text):
            return KanbanChatResult(reply=config.pipeline_refuse_message, route="info")

        m = _DONE.search(text)
        if m:
            tid = m.group(1)
            complete_tasks(tid)
            return KanbanChatResult(reply=f"Marked **{tid}** done.")

        m = _SHOW.search(text)
        if m:
            tid = m.group(1)
            task = show_task(tid)
            body = (task.get("body") or "").strip()
            extra = f"\n{body}" if body else ""
            return KanbanChatResult(
                reply=f"**{task.get('id')}** [{task.get('status')}] {task.get('title')}{extra}"
            )
    except kanban_error_type as exc:
        return KanbanChatResult(reply=f"Kanban error: {exc}", route="error")

    return None
