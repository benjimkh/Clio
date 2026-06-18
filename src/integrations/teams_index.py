"""Tier-1 teams index — parsed from teams-organization KB docs on sync (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.vault_browser import _parse_frontmatter
from src.integrations.vault_writer import build_note, write_note

CACHE_NAME = "teams_index.json"
_TEAMS_DIR = "Teams"

_SOURCE_HINTS = (
    "teams-organization",
    "ownership-map",
)
_TEAM_SECTION = re.compile(r"^##\s+(.+?)\s*$")
_SUBSECTION = re.compile(r"^###\s+(.+?)\s*$")
_BULLET = re.compile(r"^-\s+(.+?)\s*$")
_STOP = frozenset({"team", "the", "and", "for", "with", "related", "changes", "logic"})


def normalize_team_key(name: str) -> str:
    cleaned = re.sub(r"[^\w\s/-]", " ", (name or "").strip().lower())
    cleaned = re.sub(r"\s+team\s*$", "", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def _team_keywords(name: str, responsibilities: list[str], ownership: list[str]) -> list[str]:
    words: list[str] = []
    for chunk in [name, *responsibilities, *ownership]:
        for tok in re.findall(r"[a-z0-9][a-z0-9_-]{2,}", chunk.lower()):
            if tok not in _STOP and tok not in words:
                words.append(tok)
    return words[:40]


def _parse_teams_from_body(body: str, *, vault_path: str) -> list[dict[str, Any]]:
    teams: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None
    field: str | None = None

    for line_num, raw in enumerate(body.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue

        sec = _TEAM_SECTION.match(line)
        if sec:
            name = sec.group(1).strip()
            low = name.lower()
            is_team = low.endswith(" team") or name.upper() in {"DBA", "QA"}
            if not is_team or low in {"team ownership", "leadership"}:
                field = None
                continue
            if name.upper() == "QA":
                name = "QA Team"
            if current:
                teams.append(current)
            current = {
                "name": name,
                "vault_path": vault_path,
                "line": line_num,
                "lead": "",
                "members": [],
                "responsibilities": [],
                "ownership": [],
                "keywords": [],
            }
            field = None
            continue

        if current is None:
            continue

        sub = _SUBSECTION.match(line)
        if sub:
            label = sub.group(1).strip().lower()
            if label in {"team lead", "lead"}:
                field = "lead"
            elif label == "members":
                field = "members"
            elif label == "responsibilities":
                field = "responsibilities"
            elif label in {"current ownership split", "ownership split"}:
                field = "ownership"
            else:
                field = None
            continue

        if field == "lead" and line and not line.startswith("#"):
            current["lead"] = line.strip()
            field = None
            continue

        bullet = _BULLET.match(line)
        if bullet and field in {"members", "responsibilities", "ownership"}:
            current[field].append(bullet.group(1).strip())
            continue

        if field == "ownership" and line and not line.startswith("#"):
            current["ownership"].append(line.strip())

    if current:
        teams.append(current)

    for team in teams:
        team["keywords"] = _team_keywords(
            str(team.get("name") or ""),
            list(team.get("responsibilities") or []),
            list(team.get("ownership") or []),
        )
    return teams


def _dedupe_teams(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    best: dict[str, dict[str, Any]] = {}
    rank = {hint: idx for idx, hint in enumerate(_SOURCE_HINTS)}

    def doc_rank(path: str) -> int:
        lower = path.lower()
        if "knowledge/company" in lower:
            return 0
        for hint, idx in rank.items():
            if hint in lower:
                return idx + 2
        return len(rank) + 10

    for row in rows:
        key = normalize_team_key(str(row.get("name") or ""))
        if not key:
            continue
        prev = best.get(key)
        if prev is None or doc_rank(str(row.get("vault_path") or "")) <= doc_rank(
            str(prev.get("vault_path") or "")
        ):
            best[key] = row
    return list(best.values())


def build_teams_index(*, manifest: dict[str, Any] | None = None) -> dict[str, Any]:
    manifest = manifest or read_cache("doc_manifest.json") or {}
    files = manifest.get("files") or {}
    vault_root = vault_root_path()
    rows: list[dict[str, Any]] = []
    scanned = 0

    for meta in files.values():
        vault_path = str(meta.get("vault_path") or "")
        if not vault_path or not any(h in vault_path.lower() for h in _SOURCE_HINTS):
            continue
        path = vault_root / vault_path
        if not path.is_file():
            continue
        scanned += 1
        try:
            text = path.read_text(encoding="utf-8")
            _, body = _parse_frontmatter(text)
            rows.extend(_parse_teams_from_body(body, vault_path=vault_path))
        except OSError:
            continue

    by_key: dict[str, dict[str, Any]] = {}
    for row in _dedupe_teams(rows):
        key = normalize_team_key(str(row.get("name") or ""))
        if key:
            by_key[key] = row

    payload = {
        "built_at": utc_now(),
        "scanned_docs": scanned,
        "count": len(by_key),
        "teams": by_key,
    }
    write_cache(CACHE_NAME, payload)
    return payload


def read_teams_index() -> dict[str, Any]:
    return read_cache(CACHE_NAME) or {"teams": {}, "count": 0}


def lookup_teams(query: str, *, limit: int = 5) -> list[dict[str, Any]]:
    terms = [
        t
        for t in re.findall(r"[a-z0-9][a-z0-9_-]{2,}", (query or "").lower())
        if t not in _STOP
    ]
    if not terms:
        return []

    index = read_teams_index()
    teams: dict[str, dict[str, Any]] = index.get("teams") or {}
    scored: list[tuple[float, dict[str, Any]]] = []

    for row in teams.values():
        name = str(row.get("name") or "")
        keywords = [normalize_team_key(name), *(row.get("keywords") or [])]
        corpus = " ".join(keywords + list(row.get("responsibilities") or []) + list(row.get("ownership") or [])).lower()
        hits = sum(1 for t in terms if t in corpus or t in normalize_team_key(name))
        if hits == 0:
            continue
        score = hits / max(len(terms), 1)
        if normalize_team_key(name) in query.lower():
            score += 0.5
        scored.append((score, row))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [row for _, row in scored[:limit]]


def teams_vault_path(name: str) -> str:
    return f"{_TEAMS_DIR}/{name.strip()}.md"


def write_teams_vault_notes(*, index: dict[str, Any] | None = None) -> dict[str, Any]:
    index = index or read_teams_index()
    teams: dict[str, dict[str, Any]] = index.get("teams") or {}
    vault_root = vault_root_path()
    written = 0

    for row in teams.values():
        name = str(row.get("name") or "").strip()
        if not name:
            continue
        rel = teams_vault_path(name)
        dest = vault_root / rel
        lead = str(row.get("lead") or "—")
        members = row.get("members") or []
        responsibilities = row.get("responsibilities") or []
        body_lines = [
            f"# {name}",
            "",
            f"Lead: {lead}",
            "",
            "## Members",
            "",
        ]
        body_lines.extend(f"- {m}" for m in members[:12] or ["—"])
        body_lines.extend(["", "## Responsibilities", ""])
        body_lines.extend(f"- {r}" for r in responsibilities[:12] or ["—"])
        body_lines.extend(
            [
                "",
                f"Canonical source: [[teams-organization|teams-organization]]",
                "",
                "Team note — auto-generated by Clio sync.",
                "",
            ]
        )
        note = build_note(
            "\n".join(body_lines).rstrip() + "\n",
            team="Clio",
            topic="teams",
            source_repo="clio",
            source_path=f"teams/{normalize_team_key(name)}.md",
            source_sha=normalize_team_key(name),
            upstream_status="active",
            clio_mirror=False,
            title=name,
        )
        note = note.replace("clio_mirror: false", "clio_mirror: false\nclio_generated: true\nteam: true")
        write_note(dest, note)
        written += 1

    return {"written": written, "dir": _TEAMS_DIR}
