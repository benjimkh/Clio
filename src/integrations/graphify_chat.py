"""Chat fast paths: graph: / sync / status / natural doc questions."""

from __future__ import annotations

import re

from src.integrations.cache_store import read_cache
from src.integrations.chat_types import FastChatResult
from src.integrations.chat_scope import evaluate_chat_scope
from src.integrations.consult_chat import try_handle_consult_chat, try_handle_consult_prefix
from src.integrations.feature_chat import try_handle_feature_chat
from src.integrations.doc_sync import sync_all
from src.integrations.query_intents import is_query_intent
from src.integrations.entity_correction_chat import try_handle_entity_correction
from src.integrations.query_chat import handle_query_message
from src.integrations.remember_chat import try_handle_remember_chat
from src.integrations.vault_write_chat import try_handle_vault_write_chat

_GRAPH = re.compile(r"^\s*(?:/)?graph(?:\s*:\s*|\s+)(.+)$", re.I | re.S)
_SYNC = re.compile(r"^\s*(?:/)?sync(?:\s+docs?)?\s*$", re.I)
_STATUS = re.compile(r"^\s*(?:/)?(?:status|sync status)\s*$", re.I)


def try_handle_fast_chat(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult | None:
    text = (message or "").strip()
    if not text:
        return None

    if _SYNC.match(text):
        overview = sync_all(run_graphify=True)
        graphify = overview.get("graphify") or {}
        graph_note = ""
        if overview.get("graphify_error"):
            graph_note = f"\nGraph rebuild skipped: {overview['graphify_error'][:240]}"
        elif graphify.get("graphify_mode") == "async" or graphify.get("status") == "queued":
            graph_note = "\nGraph rebuild queued in background."
        return FastChatResult(
            reply=(
                f"Sync done — created {overview.get('created', 0)}, "
                f"updated {overview.get('updated', 0)}, "
                f"unchanged {overview.get('unchanged', 0)}, "
                f"stale {overview.get('stale_marked', 0)}.{graph_note}"
            ),
            agent="sync",
            route="sync",
        )

    if _STATUS.match(text):
        o = read_cache("sync_overview.json")
        if not o:
            return FastChatResult(
                reply="No sync yet — try `sync` or ./run.sh sync-docs",
                route="help",
            )
        return FastChatResult(
            reply=(
                f"Last sync: {o.get('last_sync', '—')}\n"
                f"Manifest: {o.get('total_manifest', 0)} files\n"
                f"Last changed: {o.get('changed_count', 0)}\n"
                f"Vault: {o.get('vault_root', '—')}"
            ),
            agent="sync",
            route="status",
        )

    remember = try_handle_remember_chat(text)
    if remember is not None:
        return remember

    vault = try_handle_vault_write_chat(text)
    if vault is not None:
        return vault

    correction = try_handle_entity_correction(text, history=history, session_id=session_id)
    if correction is not None:
        return correction

    consult_prefix = try_handle_consult_prefix(text, history=history, session_id=session_id)
    if consult_prefix is not None:
        return consult_prefix

    m = _GRAPH.match(text)
    if m:
        q = (m.group(1) or "").strip()
        if not q:
            return FastChatResult(reply="Usage: `graph: what does JIRA.md say about labels?`", route="help")
        return _graphify_fast_result(q, history=history, session_id=session_id)

    static, reason = evaluate_chat_scope(text)
    if reason in {"greeting", "help", "empty"}:
        return None
    if reason == "out_of_scope" and static:
        return FastChatResult(reply=static, agent="greeter", route="refused")

    consult = try_handle_consult_chat(text, history=history, session_id=session_id)
    if consult is not None:
        return consult

    feature = try_handle_feature_chat(text)
    if feature is not None:
        return feature

    # Natural-language doc / person questions → route_query (Graph tab parity)
    if is_query_intent(text):
        return _graphify_fast_result(text, history=history, session_id=session_id)

    return None


def _graphify_fast_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult:
    result, _sid = handle_query_message(question, history=history, session_id=session_id)
    return result
