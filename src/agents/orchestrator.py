"""Deterministic chat router — sync, graphify, local fallback."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.integrations.cache_store import read_cache
from src.integrations.chat_scope import evaluate_chat_scope
from src.integrations.doc_sync import sync_all
from src.integrations.graphify_chat import _graphify_fast_result
from src.integrations.query_intents import is_query_intent


@dataclass
class ChatResult:
    reply: str
    agent: str
    route: str
    query_result: dict[str, Any] | None = field(default=None)
    session_id: str | None = None
    synthesized: bool = False
    usage: dict[str, Any] | None = None


def chat_pipeline_local_fallback(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> ChatResult:
    """Last-resort local paths when Hermes is unavailable."""
    text = (message or "").strip()
    static, reason = evaluate_chat_scope(message)

    if reason == "empty":
        return ChatResult(reply=static or "Empty message.", agent="greeter", route="local")
    if reason == "greeting" and static:
        return ChatResult(reply=static, agent="greeter", route="local")
    if reason == "help" and static:
        return ChatResult(reply=static, agent="greeter", route="local")
    if reason == "out_of_scope" and static:
        return ChatResult(reply=static, agent="orchestrator", route="refused")

    lower = text.lower()

    if lower in {"help", "?"}:
        from src.integrations.chat_scope import HELP_REPLY

        return ChatResult(reply=HELP_REPLY, agent="greeter", route="local")

    if lower in {"sync", "sync docs", "sync-docs"}:
        o = sync_all(run_graphify=True)
        return ChatResult(
            reply=f"Synced — +{o.get('created', 0)} new, {o.get('updated', 0)} updated.",
            agent="sync",
            route="sync",
        )

    if lower in {"status", "sync status"}:
        o = read_cache("sync_overview.json") or {}
        return ChatResult(
            reply=f"Last sync {o.get('last_sync', 'never')} · {o.get('total_manifest', 0)} files in manifest.",
            agent="sync",
            route="status",
        )

    if is_query_intent(text):
        fast = _graphify_fast_result(text, history=history, session_id=session_id)
        return ChatResult(
            reply=fast.reply,
            agent=fast.agent,
            route=fast.route,
            query_result=fast.query_result,
            session_id=fast.session_id,
            synthesized=fast.synthesized,
            usage=fast.usage,
        )

    if static and reason == "no_scope_signal":
        return ChatResult(reply=static, agent="orchestrator", route="refused")

    return ChatResult(
        reply="Try: `sync` · `status` · or ask about Filmnet docs (graph not built yet — run Sync docs).",
        agent="orchestrator",
        route="local",
    )


def chat_pipeline(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> ChatResult:
    """CLI / legacy entry — delegates to unified dashboard chat."""
    from src.integrations.unified_chat import handle_dashboard_chat

    fast = handle_dashboard_chat(message, history=history, session_id=session_id)
    return ChatResult(
        reply=fast.reply,
        agent=fast.agent,
        route=fast.route,
        query_result=fast.query_result,
        session_id=fast.session_id,
        synthesized=fast.synthesized,
        usage=fast.usage,
    )
