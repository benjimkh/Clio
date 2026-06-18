"""Dashboard chat routing — sync/graph local; general → Hermes."""

from __future__ import annotations

import re

from forge_hermes_bridge import resolve_chat_route

from src.integrations.chat_scope import evaluate_chat_scope
from src.integrations.hermes_chat import PROFILE_SLUG

_LOCAL = re.compile(
    r"\b(sync|status|graph:|graphify|vault|obsidian|docs?|filmnet|manifest|repo|ios|team|technology|player|jira|consult|strategy|roadmap|business|feature)\b",
    re.I,
)


def _prefer_local(message: str) -> bool:
    text = (message or "").strip()
    if _LOCAL.search(text):
        return True
    _, reason = evaluate_chat_scope(message)
    if reason != "allowed":
        return True
    return False


def resolve_dashboard_chat_route(message: str, *, backend_setting: str = "hermes") -> str:
    return resolve_chat_route(
        message,
        profile_slug=PROFILE_SLUG,
        backend_setting=backend_setting,
        prefer_local=_prefer_local,
    )
