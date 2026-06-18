"""Tier-1 query audit log — spot misroutes without LLM."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.config import DATA_DIR
from src.integrations.cache_store import utc_now

QUERY_LOG = DATA_DIR / "audit" / "query.log"


def log_query_route(
    question: str,
    result: dict[str, Any],
    *,
    history_len: int = 0,
) -> None:
    entry = {
        "ts": utc_now(),
        "question": (question or "").strip()[:500],
        "route": result.get("query_route") or (result.get("summary") or {}).get("algorithm"),
        "fallback": bool(result.get("query_fallback")),
        "rejected_headline": result.get("graphify_rejected"),
        "headline": str(result.get("headline") or "")[:200],
        "doc_count": len(result.get("documents") or []),
        "history_len": history_len,
    }
    QUERY_LOG.parent.mkdir(parents=True, exist_ok=True)
    with QUERY_LOG.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_query_log(*, limit: int = 20) -> list[dict[str, Any]]:
    """Return most recent query log entries (newest first)."""
    if not QUERY_LOG.is_file():
        return []
    try:
        lines = QUERY_LOG.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    entries: list[dict[str, Any]] = []
    for line in lines[-limit:]:
        line = line.strip()
        if not line:
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    entries.reverse()
    return entries
