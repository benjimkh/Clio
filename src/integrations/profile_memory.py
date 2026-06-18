"""Hermes MEMORY.md → tier-1 convert/query bias (0 LLM)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import load_vault_map
from src.integrations.hermes_chat import PROFILE_SLUG

_FARSI = re.compile(r"[\u0600-\u06FF]")
_BULLET = re.compile(r"^\s*[-*]\s+(.+)$")
_MAX_BULLETS = 24


def _memory_path() -> Path:
    return Path.home() / ".hermes" / "profiles" / PROFILE_SLUG / "MEMORY.md"


def _teams() -> list[str]:
    cfg = load_vault_map()
    raw = cfg.get("teams") or []
    teams = [str(t) for t in raw if t]
    return teams or ["Mobile", "QA", "Tech", "General", "Weeklies"]


def load_memory_bullets(*, limit: int = _MAX_BULLETS) -> list[str]:
    path = _memory_path()
    if not path.is_file():
        return []
    bullets: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = _BULLET.match(line)
        if not m:
            continue
        text = m.group(1).strip()
        if text and not text.startswith("#"):
            bullets.append(text)
    return bullets[-limit:]


def memory_team_boosts(text: str) -> dict[str, int]:
    """Keyword boosts from MEMORY.md bullets — same slot as learned_convert."""
    sample = text or ""
    lower = sample.lower()
    has_farsi = bool(_FARSI.search(sample))
    boosts: dict[str, int] = {}

    for bullet in load_memory_bullets():
        bl = bullet.lower()
        for team in _teams():
            tl = team.lower()
            if tl not in bl and team not in bullet:
                continue
            weight = 2
            if "default team" in bl or "→" in bullet or "->" in bullet or "go to" in bl:
                weight = 3
            if any(k in bl for k in ("farsi", "persian", "فارسی")):
                if has_farsi:
                    weight = max(weight, 4)
                else:
                    continue
            boosts[team] = max(boosts.get(team, 0), weight)
    if not boosts and has_farsi:
        for bullet in load_memory_bullets():
            bl = bullet.lower()
            if "farsi" in bl or "persian" in bl or "فارسی" in bullet:
                for team in _teams():
                    if team.lower() in bl:
                        boosts[team] = max(boosts.get(team, 0), 4)
    return boosts


def memory_hints(text: str) -> list[str]:
    boosts = memory_team_boosts(text)
    if not boosts:
        bullets = load_memory_bullets(limit=3)
        if bullets:
            return [f"Memory: {bullets[-1][:120]}"]
        return []
    top = max(boosts.items(), key=lambda x: x[1])
    return [f"Memory preference: team {top[0]} ({top[1]} boost)."]


def memory_context_block(*, max_chars: int = 900) -> str:
    bullets = load_memory_bullets()
    if not bullets:
        return ""
    lines = ["User preferences (from MEMORY.md):"]
    used = len(lines[0])
    for bullet in bullets[-8:]:
        line = f"- {bullet.strip()}"
        if used + len(line) > max_chars:
            break
        lines.append(line)
        used += len(line)
    return "\n".join(lines) if len(lines) > 1 else ""


def memory_snapshot() -> dict[str, Any]:
    bullets = load_memory_bullets()
    return {
        "path": str(_memory_path()),
        "available": _memory_path().is_file(),
        "count": len(bullets),
        "recent": bullets[-3:],
    }
