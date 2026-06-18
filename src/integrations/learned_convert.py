"""Learn vault convert layout from successful writes and user overrides (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.cache_store import read_cache, utc_now, write_cache

_CACHE = "learned/convert_preferences.json"
_MAX_ENTRIES = 40
_WORD = re.compile(r"[A-Za-z\u0600-\u06FF]{3,}")
_STOP = frozenset(
    {
        "the",
        "and",
        "for",
        "with",
        "this",
        "that",
        "from",
        "your",
        "note",
        "document",
        "guide",
        "filmnet",
        "vault",
        "docs",
        "root",
    }
)


def _load() -> dict[str, Any]:
    data = read_cache(_CACHE)
    if not isinstance(data.get("entries"), list):
        return {"entries": [], "updated_at": utc_now()}
    return data


def _save(data: dict[str, Any]) -> None:
    data["updated_at"] = utc_now()
    write_cache(_CACHE, data)


def extract_keywords(title: str, body: str, *, limit: int = 8) -> list[str]:
    text = f"{title}\n{body}"[:2500].lower()
    out: list[str] = []
    for word in _WORD.findall(text):
        if word in _STOP or word in out:
            continue
        out.append(word)
        if len(out) >= limit:
            break
    return out


def record_convert_preference(
    *,
    title: str,
    body: str,
    team: str,
    topic: str,
    template: str,
    translated: bool = False,
) -> dict[str, Any]:
    """Append a layout preference from a successful convert write."""
    keywords = extract_keywords(title, body)
    entry = {
        "ts": utc_now(),
        "team": team,
        "topic": topic,
        "template": template,
        "keywords": keywords,
        "translated": bool(translated),
    }
    data = _load()
    entries: list[dict[str, Any]] = list(data.get("entries") or [])
    entries.append(entry)
    data["entries"] = entries[-_MAX_ENTRIES:]
    _save(data)
    return entry


def boost_team_scores(scores: list[tuple[str, int]], text: str) -> list[tuple[str, int]]:
    """Raise team scores when learned keywords match pasted content."""
    boosts = _team_boosts(text)
    if not boosts:
        return scores
    merged: dict[str, int] = {team: score + boosts.get(team, 0) for team, score in scores}
    return sorted(merged.items(), key=lambda x: (-x[1], x[0]))


def preference_hints(text: str) -> list[str]:
    boosts = _team_boosts(text)
    if not boosts:
        return []
    top = max(boosts.items(), key=lambda x: x[1])
    if top[1] < 2:
        return []
    return [f"Learned preference: similar docs often use team {top[0]}."]


def _team_boosts(text: str) -> dict[str, int]:
    from src.integrations.profile_memory import memory_team_boosts

    lower = text.lower()
    tokens = set(_WORD.findall(lower))
    boosts: dict[str, int] = dict(memory_team_boosts(text))
    for entry in _load().get("entries") or []:
        team = str(entry.get("team") or "")
        if not team:
            continue
        keywords = entry.get("keywords") or []
        hits = sum(1 for kw in keywords if kw in lower or kw in tokens)
        if hits == 0:
            continue
        boosts[team] = boosts.get(team, 0) + min(hits + 1, 4)
    return boosts
