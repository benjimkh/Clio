"""Hermes session token deltas from ~/.hermes/state.db (0 LLM)."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from src.integrations.cache_store import append_audit

_STATE_DB = Path.home() / ".hermes" / "state.db"


def _session_row(session_id: str | None) -> dict[str, Any] | None:
    if not session_id or not _STATE_DB.is_file():
        return None
    try:
        conn = sqlite3.connect(f"file:{_STATE_DB}?mode=ro", uri=True, timeout=1.0)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            """
            SELECT input_tokens, output_tokens, cache_read_tokens,
                   cache_write_tokens, reasoning_tokens, model
            FROM sessions WHERE id = ?
            """,
            (session_id,),
        ).fetchone()
        conn.close()
    except (OSError, sqlite3.Error):
        return None
    return dict(row) if row else None


def snapshot_session_tokens(session_id: str | None) -> dict[str, int]:
    row = _session_row(session_id)
    if not row:
        return {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "cache_read_tokens": 0,
            "cache_write_tokens": 0,
            "reasoning_tokens": 0,
            "total_tokens": 0,
        }
    prompt = int(row.get("input_tokens") or 0)
    completion = int(row.get("output_tokens") or 0)
    cache_read = int(row.get("cache_read_tokens") or 0)
    cache_write = int(row.get("cache_write_tokens") or 0)
    reasoning = int(row.get("reasoning_tokens") or 0)
    total = prompt + completion + cache_read + cache_write + reasoning
    return {
        "prompt_tokens": prompt,
        "completion_tokens": completion,
        "cache_read_tokens": cache_read,
        "cache_write_tokens": cache_write,
        "reasoning_tokens": reasoning,
        "total_tokens": total,
    }


def usage_delta(before: dict[str, int], after: dict[str, int]) -> dict[str, int]:
    keys = (
        "prompt_tokens",
        "completion_tokens",
        "cache_read_tokens",
        "cache_write_tokens",
        "reasoning_tokens",
        "total_tokens",
    )
    return {key: max(0, int(after.get(key) or 0) - int(before.get(key) or 0)) for key in keys}


def session_model(session_id: str | None) -> str:
    row = _session_row(session_id)
    return str(row.get("model") or "") if row else ""


def record_hermes_usage(
    *,
    agent: str,
    route: str,
    session_id: str | None,
    usage: dict[str, int],
    model: str = "",
) -> dict[str, Any]:
    payload = {
        "backend": "hermes",
        "agent": agent,
        "route": route,
        "session_id": session_id,
        "model": model or session_model(session_id) or "clio profile",
        **usage,
    }
    if usage.get("total_tokens"):
        append_audit("hermes_usage", **payload)
    return payload


def attach_hermes_usage(
    result: Any,
    *,
    before_tokens: dict[str, int],
    agent: str | None = None,
    route: str | None = None,
) -> Any:
    """Fill ``result.usage`` from state.db delta after a Hermes CLI turn."""
    sid = getattr(result, "session_id", None)
    after = snapshot_session_tokens(sid)
    delta = usage_delta(before_tokens, after)
    usage = record_hermes_usage(
        agent=agent or getattr(result, "agent", None) or "hermes",
        route=route or getattr(result, "route", None) or "hermes",
        session_id=sid,
        usage=delta,
    )
    result.usage = usage
    return result
