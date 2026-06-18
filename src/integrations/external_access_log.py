"""Tier-1 log of external vault API calls (intake, panel gateway, etc.)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR
from src.integrations.cache_store import utc_now

ACCESS_LOG = DATA_DIR / "audit" / "external_access.jsonl"
_MAX_READ = 500


def resolve_external_agent(
    *,
    query_agent: str | None = None,
    header_agent: str | None = None,
) -> str:
    """Agent id from query param or X-Filmnet-Agent / X-Clio-Agent header."""
    for raw in (query_agent, header_agent):
        name = (raw or "").strip()
        if name:
            return name[:80]
    return "dashboard"


def log_external_access(
    *,
    agent: str,
    endpoint: str,
    query: str = "",
    path: str = "",
    team: str | None = None,
    result_count: int = 0,
    ok: bool = True,
    client_host: str | None = None,
    error: str | None = None,
) -> None:
    row: dict[str, Any] = {
        "ts": utc_now(),
        "agent": (agent or "unknown")[:80],
        "endpoint": endpoint,
        "query": (query or "")[:500],
        "path": (path or "")[:240],
        "team": (team or "")[:40] or None,
        "result_count": int(result_count),
        "ok": bool(ok),
        "client": (client_host or "")[:64] or None,
    }
    if error:
        row["error"] = error[:240]
    ACCESS_LOG.parent.mkdir(parents=True, exist_ok=True)
    with ACCESS_LOG.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")


def read_external_access_log(
    *,
    limit: int = 50,
    agent: str | None = None,
) -> list[dict[str, Any]]:
    """Newest-first access rows. Optional substring filter on agent name."""
    if not ACCESS_LOG.is_file():
        return []
    try:
        lines = ACCESS_LOG.read_text(encoding="utf-8").splitlines()
    except OSError:
        return []
    cap = min(max(limit, 1), _MAX_READ)
    filt = (agent or "").strip().lower()
    entries: list[dict[str, Any]] = []
    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        if filt and filt not in str(row.get("agent") or "").lower():
            continue
        entries.append(row)
        if len(entries) >= cap:
            break
    return entries


def intake_access_summary(*, within_minutes: int = 60) -> dict[str, Any]:
    """Stats for dashboard — is filmnet-intake reaching Clio?"""
    entries = read_external_access_log(limit=_MAX_READ, agent="intake")
    now = datetime.now(timezone.utc)
    recent: list[dict[str, Any]] = []
    last_ts: str | None = None
    for row in entries:
        ts_raw = row.get("ts")
        if not ts_raw:
            continue
        try:
            ts = datetime.fromisoformat(str(ts_raw).replace("Z", "+00:00"))
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)
        except ValueError:
            continue
        age_min = (now - ts).total_seconds() / 60.0
        if age_min <= within_minutes:
            recent.append(row)
            if last_ts is None:
                last_ts = str(ts_raw)
    ok_recent = sum(1 for r in recent if r.get("ok"))
    return {
        "connected": bool(recent),
        "requests_recent": len(recent),
        "ok_recent": ok_recent,
        "last_at": last_ts,
        "window_minutes": within_minutes,
        "agent": "filmnet-intake",
    }
