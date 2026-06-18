"""Dashboard fast path: remember: → Hermes memory."""

from __future__ import annotations

import re

from forge_hermes_bridge import HermesChatError

from src.integrations.chat_types import FastChatResult
from src.integrations.hermes_chat import PROFILE_SLUG, run_hermes_remember

_REMEMBER = re.compile(r"^\s*(?:/)?remember(?:\s*:\s*|\s+)(.*)$", re.I | re.S)
_REMEMBER_BARE = re.compile(r"^\s*(?:/)?remember\s*$", re.I)


def try_handle_remember_chat(message: str) -> FastChatResult | None:
    text = (message or "").strip()
    if _REMEMBER_BARE.match(text):
        return FastChatResult(
            reply="Usage: `remember: your preference or workflow habit`",
            agent="memory",
            route="help",
        )

    match = _REMEMBER.match(text)
    if not match:
        return None

    fact = (match.group(1) or "").strip()
    if not fact:
        return FastChatResult(
            reply="Usage: `remember: your preference or workflow habit`",
            agent="memory",
            route="help",
        )

    try:
        result = run_hermes_remember(fact, timeout=120)
    except HermesChatError as exc:
        return FastChatResult(
            reply=f"Could not save memory: {exc}",
            agent="memory",
            route="error",
        )

    try:
        from src.integrations.agent_db import get_agent_store

        get_agent_store().upsert_memory(
            category="user",
            phrase=fact[:200],
            content=fact,
            source="remember",
        )
    except Exception:
        pass

    return FastChatResult(
        reply=result.reply,
        agent=result.agent,
        route="remember",
    )
