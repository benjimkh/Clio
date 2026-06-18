"""Agent call + LM token totals from audit log (Clio dashboard header + Agents tab)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, get_settings

_AGENT_EVENTS: dict[str, str] = {
    "greeter_reply": "greeter",
    "greeter_handoff": "greeter",
    "greeter_scope_gate": "greeter",
    "dashboard_chat_fast": "orchestrator",
    "dashboard_chat_local": "orchestrator",
    "dashboard_chat_hermes": "hermes",
    "sync_docs": "sync",
    "graphify_update": "graphify",
    "graphify_query": "graphify",
}

_LABELS = {
    "greeter": "Greeter",
    "orchestrator": "Orchestrator",
    "sync": "Sync",
    "graphify": "Graphify",
    "hermes": "Hermes",
    "synth": "Query LLM",
    "convert": "Convert",
    "highlights": "Highlights",
}


def _today_utc() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _canonical_model_key(model_id: str, *, route: str = "") -> str:
    """Bucket LM Studio ids into dashboard chips (9B / 14B / other)."""
    settings = get_settings()
    mid = (model_id or "").lower()
    route_l = (route or "").lower()

    if route_l == "backend_repo_analyze":
        return "qwen-14b-local"
    if mid in {
        settings.lmstudio_model_14b.lower(),
        settings.clio_backend_analyze_model_id.lower(),
    }:
        return "qwen-14b-local"
    if "14b" in mid or "coder-14b" in mid:
        return "qwen-14b-local"
    if mid == settings.lmstudio_model_9b.lower() or ("9b" in mid and "14b" not in mid):
        return "qwen-9b-local"
    return model_id or "lmstudio"


def _model_label(model_id: str, *, local: bool = True, route: str = "") -> str:
    key = _canonical_model_key(model_id, route=route)
    if key == "qwen-14b-local":
        return "Qwen 14B"
    if key == "qwen-9b-local":
        return "Qwen 9B"
    settings = get_settings()
    if model_id == settings.lmstudio_model_14b:
        return "Qwen 14B"
    if model_id == settings.lmstudio_model_9b:
        return "Qwen 9B"
    if not local:
        from src.integrations.claude_code import _claude_model_label

        return _claude_model_label(model_id)
    if not model_id:
        return "LM Studio"
    short = model_id.rsplit("/", 1)[-1]
    return short[:24]


def get_usage_summary() -> dict[str, Any]:
    path = DATA_DIR / "audit" / "actions.jsonl"
    counts: dict[str, int] = {k: 0 for k in _LABELS}
    today_counts: dict[str, int] = {k: 0 for k in _LABELS}
    token_totals: dict[str, int] = {k: 0 for k in _LABELS}
    today_tokens: dict[str, int] = {k: 0 for k in _LABELS}
    model_stats: dict[str, dict[str, Any]] = {}
    today = _today_utc()

    if path.is_file():
        try:
            lines = path.read_text(encoding="utf-8").strip().splitlines()[-1200:]
        except OSError:
            lines = []
        for line in lines:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            event = str(row.get("event") or "")
            ts = str(row.get("ts") or "")
            is_today = ts.startswith(today)

            if event == "lmstudio_usage":
                agent = str(row.get("agent") or "synth")
                if agent not in token_totals:
                    agent = "synth"
                tokens = int(row.get("total_tokens") or 0)
                token_totals[agent] += tokens
                counts[agent] += 1
                if is_today:
                    today_tokens[agent] += tokens
                    today_counts[agent] += 1
                model_id = str(row.get("model") or "")
                route = str(row.get("route") or "")
                bucket_key = _canonical_model_key(model_id, route=route)
                bucket = model_stats.setdefault(
                    bucket_key,
                    {
                        "id": bucket_key,
                        "label": _model_label(model_id, local=True, route=route),
                        "calls": 0,
                        "today_calls": 0,
                        "total_tokens": 0,
                        "today_tokens": 0,
                        "cost_usd": 0.0,
                        "today_cost_usd": 0.0,
                        "local": True,
                    },
                )
                bucket["calls"] += 1
                bucket["total_tokens"] += tokens
                if is_today:
                    bucket["today_calls"] += 1
                    bucket["today_tokens"] += tokens
                continue

            if event == "hermes_usage":
                agent = str(row.get("agent") or "hermes")
                if agent not in token_totals:
                    agent = "hermes"
                tokens = int(row.get("total_tokens") or 0)
                token_totals[agent] += tokens
                counts[agent] += 1
                if is_today:
                    today_tokens[agent] += tokens
                    today_counts[agent] += 1
                model_id = str(row.get("model") or "clio profile")
                bucket = model_stats.setdefault(
                    model_id,
                    {
                        "id": model_id,
                        "label": model_id[:24] or "Hermes",
                        "calls": 0,
                        "today_calls": 0,
                        "total_tokens": 0,
                        "today_tokens": 0,
                        "cost_usd": 0.0,
                        "today_cost_usd": 0.0,
                        "local": False,
                    },
                )
                bucket["calls"] += 1
                bucket["total_tokens"] += tokens
                if is_today:
                    bucket["today_calls"] += 1
                    bucket["today_tokens"] += tokens
                continue

            if event == "claude_usage":
                agent = str(row.get("agent") or "claude")
                if agent not in token_totals:
                    agent = "synth"
                tokens = int(row.get("total_tokens") or 0)
                cost = float(row.get("cost_usd") or 0)
                token_totals[agent] += tokens
                counts[agent] += 1
                if is_today:
                    today_tokens[agent] += tokens
                    today_counts[agent] += 1
                model_id = str(row.get("model") or get_settings().claude_model)
                bucket = model_stats.setdefault(
                    model_id,
                    {
                        "id": model_id,
                        "label": _model_label(model_id, local=False),
                        "calls": 0,
                        "today_calls": 0,
                        "total_tokens": 0,
                        "today_tokens": 0,
                        "cost_usd": 0.0,
                        "today_cost_usd": 0.0,
                        "local": False,
                    },
                )
                bucket["calls"] += 1
                bucket["total_tokens"] += tokens
                bucket["cost_usd"] = round(float(bucket.get("cost_usd") or 0) + cost, 6)
                if is_today:
                    bucket["today_calls"] += 1
                    bucket["today_tokens"] += tokens
                    bucket["today_cost_usd"] = round(
                        float(bucket.get("today_cost_usd") or 0) + cost, 6
                    )
                continue

            agent = _AGENT_EVENTS.get(event)
            if event == "dashboard_chat_fast":
                agent = str(row.get("agent") or "orchestrator")
                if agent in ("sync", "graphify"):
                    pass
                elif agent not in counts:
                    agent = "orchestrator"
            if not agent or agent not in counts:
                continue
            counts[agent] += 1
            if is_today:
                today_counts[agent] += 1

    agents = []
    for aid, label in _LABELS.items():
        agents.append(
            {
                "id": aid,
                "label": label,
                "calls": counts[aid],
                "today_calls": today_counts[aid],
                "total_tokens": token_totals[aid],
                "today_tokens": today_tokens[aid],
                "cost_usd": 0,
                "local": aid != "hermes",
            }
        )

    models = sorted(
        model_stats.values(),
        key=lambda m: int(m.get("total_tokens") or 0),
        reverse=True,
    )
    return {
        "agents": agents,
        "models": models,
        "updated_at": datetime.now(timezone.utc).isoformat(),
    }
