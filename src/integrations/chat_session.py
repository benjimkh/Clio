"""Server-side chat sessions — history + last entity for query continuity."""

from __future__ import annotations

import re
import uuid
from typing import Any

from src.integrations.cache_store import read_cache, utc_now, write_cache

_MAX_TURNS = 12


def _cache_key(session_id: str) -> str:
    safe = re.sub(r"[^a-zA-Z0-9_-]", "", session_id)[:64]
    return f"chat_session_{safe}.json"


def load_session(session_id: str | None) -> tuple[str, dict[str, Any]]:
    sid = (session_id or "").strip() or uuid.uuid4().hex[:12]
    data = read_cache(_cache_key(sid))
    if not data:
        data = {
            "session_id": sid,
            "created_at": utc_now(),
            "turns": [],
            "last_entity": None,
            "last_query_route": None,
            "last_vault_path": None,
            "hermes_session_id": None,
        }
    data["session_id"] = sid
    return sid, data


def merge_history(
    session_turns: list[dict[str, str]] | None,
    client_history: list[dict[str, str]] | None,
) -> list[dict[str, str]]:
    """Prefer server session; fall back to client-provided history."""
    base = list(session_turns or [])
    if not base and client_history:
        base = list(client_history)
    return base[-_MAX_TURNS:]


def _extract_entity(result: dict[str, Any] | None) -> str | None:
    if not result:
        return None
    route = str(result.get("query_route") or "")
    if not route.startswith(("hybrid_person", "person_")):
        return None
    summary = result.get("summary") or {}
    starts = summary.get("starts") or []
    if starts:
        return str(starts[0])
    headline = str(result.get("headline") or "")
    if "—" in headline:
        return headline.split("—", 1)[0].strip()
    return None


def record_turn(
    session: dict[str, Any],
    *,
    user: str,
    assistant: str,
    query_result: dict[str, Any] | None = None,
) -> None:
    turns: list[dict[str, str]] = list(session.get("turns") or [])
    turns.append({"role": "user", "content": user.strip()[:2000]})
    turns.append({"role": "assistant", "content": assistant.strip()[:4000]})
    session["turns"] = turns[-_MAX_TURNS:]
    session["updated_at"] = utc_now()

    if query_result:
        session["last_query_route"] = query_result.get("query_route")
        entity = _extract_entity(query_result)
        if entity:
            session["last_entity"] = entity
        docs = query_result.get("documents") or []
        if docs:
            session["last_vault_path"] = docs[0].get("vault_path")


def save_session(session_id: str, session: dict[str, Any]) -> None:
    write_cache(_cache_key(session_id), session)


def record_feature_bake(
    session: dict[str, Any],
    *,
    title: str,
    slug: str,
    body: str,
    idea: str = "",
    vault_path: str = "",
) -> None:
    """Remember last bake so user can queue Athena Jira drafts in a follow-up message."""
    session["last_feature_bake"] = {
        "title": title,
        "slug": slug,
        "vault_path": vault_path,
        "idea": idea[:500],
        "body": (body or "")[:24_000],
        "recorded_at": utc_now(),
    }


def build_session_envelope(session: dict[str, Any], history: list[dict[str, str]] | None = None) -> str:
    """Compact Clio session context for Hermes turns (0 LLM)."""
    from src.integrations.profile_memory import memory_context_block

    lines: list[str] = []
    memory = memory_context_block(max_chars=480)
    if memory:
        lines.append(memory)
    entity = session.get("last_entity")
    route = session.get("last_query_route")
    vault_path = session.get("last_vault_path")
    if entity:
        lines.append(f"Last person discussed: {entity}")
    if route:
        lines.append(f"Last query route: {route}")
    if vault_path:
        lines.append(f"Last vault doc: `{vault_path}`")

    turns = history if history is not None else list(session.get("turns") or [])
    recent = turns[-6:]
    if recent:
        lines.append("Recent Clio chat:")
        for turn in recent:
            role = turn.get("role", "user")
            content = (turn.get("content") or "").strip()[:320]
            if content:
                lines.append(f"- {role}: {content}")

    if not lines:
        return ""
    return "Clio session context (use for continuity; prefer Filmnet vault facts when relevant):\n" + "\n".join(lines)
