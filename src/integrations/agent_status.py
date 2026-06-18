"""Agent health for Clio dashboard Agents tab."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, get_settings
from src.integrations.cache_store import read_cache
from src.integrations.graphify_bridge import is_available
from src.integrations.graphify_stats import get_graph_stats
from src.integrations.token_usage import get_usage_summary

EVENT_AGENT_MAP = {
    "greeter_reply": "greeter",
    "greeter_handoff": "greeter",
    "dashboard_chat_fast": "orchestrator",
    "dashboard_chat_local": "orchestrator",
    "dashboard_chat_hermes": "hermes",
    "sync_docs": "sync",
    "graphify_update": "graphify",
    "graphify_query": "graphify",
}


def _parse_ts(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _last_activity() -> dict[str, str]:
    path = DATA_DIR / "audit" / "actions.jsonl"
    if not path.is_file():
        return {}
    last: dict[str, str] = {}
    try:
        lines = path.read_text(encoding="utf-8").strip().splitlines()[-400:]
    except OSError:
        return {}
    for line in lines:
        try:
            row = json.loads(line)
        except json.JSONDecodeError:
            continue
        event = str(row.get("event") or "")
        agent = EVENT_AGENT_MAP.get(event)
        if event == "lmstudio_usage":
            agent = str(row.get("agent") or "synth")
        if event == "hermes_usage":
            agent = str(row.get("agent") or "hermes")
        if event == "claude_usage":
            agent = str(row.get("agent") or "synth")
        if event == "dashboard_chat_fast":
            agent = str(row.get("agent") or "orchestrator")
        if not agent:
            continue
        ts = str(row.get("ts") or "")
        if ts:
            last[agent] = ts
    return last


def _hermes_status() -> dict[str, Any]:
    profile = Path.home() / ".hermes" / "profiles" / "clio"
    ok = profile.is_dir()
    return {"ok": ok, "detail": str(profile) if ok else "Run ./run.sh hermes-sync"}


def _score(*, online: bool, calls: int, last_ts: str | None) -> int:
    score = 70 if online else 20
    score += min(calls * 5, 20)
    if last_ts:
        dt = _parse_ts(last_ts)
        if dt:
            age_h = (datetime.now(timezone.utc) - dt).total_seconds() / 3600
            if age_h < 1:
                score += 10
            elif age_h < 24:
                score += 5
    return min(100, max(0, score))


def _sync_overview() -> dict[str, Any]:
    return read_cache("sync_overview.json") or {}


def _health_note(
    agent_id: str,
    *,
    online: bool,
    graph_ok: bool,
    hermes_ok: bool,
    sync_overview: dict[str, Any] | None = None,
) -> str:
    sync_overview = sync_overview if sync_overview is not None else _sync_overview()
    if agent_id == "sync":
        sync_errors = sync_overview.get("errors") or []
        if sync_errors:
            n = len(sync_errors)
            return f"Mirror errors ({n}) — see Overview"
        if not sync_overview.get("last_sync"):
            return "No sync yet — click Sync docs"
        if sync_overview.get("graphify_error"):
            return "Mirror OK — graph rebuild needs Rebuild graph"
        return "All checks passed"
    if agent_id == "graphify" and not graph_ok:
        return "Graph not built — run Sync docs or Rebuild graph"
    if agent_id == "hermes" and not hermes_ok:
        return "Profile missing — run ./run.sh hermes-sync"
    if not online:
        return "Offline — check configuration"
    return "All checks passed"


def get_agents_status(*, graph_stats: dict[str, Any] | None = None) -> dict[str, Any]:
    usage = get_usage_summary()
    usage_by_id = {a["id"]: a for a in usage.get("agents") or []}
    last = _last_activity()
    hermes = _hermes_status()
    graph_stats = graph_stats if graph_stats is not None else get_graph_stats()
    graph_ok = bool(graph_stats.get("available"))
    sync_overview = _sync_overview()
    sync_errors = sync_overview.get("errors") or []
    sync_ok = bool(sync_overview.get("last_sync")) and not sync_errors

    defs = [
        {
            "id": "greeter",
            "name": "Greeter",
            "model": "Qwen 9B",
            "layer": "local",
            "role": "Greetings · scope gate · help",
            "online": True,
            "detail": "forge_greeter · clio profile",
            "triggers": ["hello", "help", "سلام", "what's the weather? (refusal)"],
        },
        {
            "id": "orchestrator",
            "name": "Orchestrator",
            "model": "Python",
            "layer": "routing",
            "role": "sync · status · graphify · route chat",
            "online": True,
            "detail": "Deterministic barricade · 0 LLM on cron",
            "triggers": ["kanban list", "corrections routing", "fallback when no fast path"],
        },
        {
            "id": "sync",
            "name": "Doc Sync",
            "model": "Tier-1",
            "layer": "routing",
            "role": "Filmnet-KMP docs → Obsidian vault",
            "online": sync_ok,
            "detail": (
                f"Last sync {sync_overview.get('last_sync', '—')[:19]}"
                if sync_overview.get("last_sync")
                else "0 LLM · manifest + mark_stale"
            ),
            "triggers": ["sync", "status"],
        },
        {
            "id": "graphify",
            "name": "Graphify",
            "model": "AST graph",
            "layer": "local",
            "role": "Vault corpus · budget query",
            "online": graph_ok,
            "detail": (
                f"{graph_stats.get('nodes', 0)} nodes · {graph_stats.get('edges', 0)} edges"
                if graph_ok
                else "Run Rebuild graph or ./run.sh sync-docs"
            ),
            "triggers": ["who is benyamin?", "JIRA labels", "player architecture", "graph: …"],
        },
        {
            "id": "synth",
            "name": "Query synth",
            "model": get_settings().lmstudio_model_9b,
            "layer": "local",
            "role": "Retrieve-then-synthesize · consult · plan",
            "online": True,
            "detail": "LM Studio · tier-1 retrieval + bounded Qwen 9B",
            "triggers": ["Consult tab", "Plan tab", "graphify queries when LM Studio is up"],
        },
        {
            "id": "hermes",
            "name": "Hermes",
            "model": "clio profile",
            "layer": "cloud",
            "role": "Memory · preferences · off-pipeline chat",
            "online": hermes["ok"],
            "detail": hermes["detail"],
            "triggers": ["remember: …", "Open in-scope chat without doc keywords"],
        },
    ]

    agents: list[dict[str, Any]] = []
    radar_values: list[float] = []
    for d in defs:
        u = usage_by_id.get(d["id"]) or {}
        calls = int(u.get("calls") or 0)
        last_ts = last.get(d["id"])
        score = _score(online=d["online"], calls=calls, last_ts=last_ts)
        status = "online" if d["online"] else "offline"
        if d["online"] and calls == 0 and d["id"] not in {"orchestrator", "sync"}:
            status = "idle"
        agents.append(
            {
                **d,
                "status": status,
                "calls": calls,
                "today_calls": int(u.get("today_calls") or 0),
                "tokens": int(u.get("total_tokens") or 0),
                "today_tokens": int(u.get("today_tokens") or 0),
                "cost_usd": 0.0,
                "last_active": last_ts,
                "score": score,
                "health_note": _health_note(
                    d["id"],
                    online=d["online"],
                    graph_ok=graph_ok,
                    hermes_ok=bool(hermes["ok"]),
                    sync_overview=sync_overview,
                ),
            }
        )
        radar_values.append(float(score))

    return {
        "updated_at": datetime.now(timezone.utc).isoformat(),
        "hermes": hermes,
        "graphify": graph_stats,
        "agents": agents,
        "radar": {"labels": [a["name"] for a in agents], "values": radar_values},
    }
