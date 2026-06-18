"""Tier-1 people index — parsed from teams/ownership KB docs on sync (0 LLM)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.vault_browser import _parse_frontmatter

CACHE_NAME = "people_index.json"
_SEED_REL = "Clio/graph-seeds/people.md"

_SOURCE_HINTS = (
    "teams-organization",
    "ownership-map",
    "company-product-context",
    "ownership-and-approval",
    "approval-rules",
)
_NAME_LINE = re.compile(
    r"^\*\*Name:\*\*\s*(?:\[\[People/[^\]|]+\|([^\]]+)\]\]|(.+?))\s*$",
    re.I,
)
_MEMBER_LINE = re.compile(r"^-\s+(.+?)\s*$")
_PAREN_ALIAS = re.compile(r'^(.+?)\s*\("([^"]+)"\)\s*$')
_SECTION = re.compile(r"^(#{1,6})\s+(.+)$")
_SUBSECTION = re.compile(r"^###\s+(.+)$")


def normalize_person_key(name: str) -> str:
    cleaned = re.sub(r"[^\w\s'-]", " ", (name or "").strip().lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def _clean_person_name(raw: str) -> str:
    text = (raw or "").strip()
    text = re.sub(r"\s*\([^)]*\)\s*$", "", text).strip()
    text = re.sub(r"\s*—.*$", "", text).strip()
    return text.strip(" -*_")


def _parse_people_from_body(body: str, *, vault_path: str) -> list[dict[str, Any]]:
    people: list[dict[str, Any]] = []
    section = ""
    subsection = ""
    pending_role: str | None = None
    team = ""

    for line_num, raw in enumerate(body.splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue

        sec = _SECTION.match(line)
        if sec and int(len(sec.group(1))) <= 2:
            section = sec.group(2).strip()
            if "team" in section.lower():
                team = section
            subsection = ""
            pending_role = None
            continue

        sub = _SUBSECTION.match(line)
        if sub:
            subsection = sub.group(1).strip()
            low = subsection.lower()
            if low in {"team lead", "lead"}:
                pending_role = subsection
            elif low == "members":
                pending_role = "Member"
            else:
                pending_role = None
            continue

        name_match = _NAME_LINE.match(line)
        if name_match:
            name = _clean_person_name(name_match.group(1) or name_match.group(2) or "")
            if len(name) >= 2:
                role = subsection or section or team
                people.append(
                    _person_row(
                        name=name,
                        vault_path=vault_path,
                        line=line_num,
                        role=role,
                        snippet=line,
                        section=section,
                    )
                )
            pending_role = None
            continue

        if pending_role and pending_role.lower() in {"team lead", "lead"}:
            name = _clean_person_name(line)
            if name and not name.lower().startswith("no "):
                people.append(
                    _person_row(
                        name=name,
                        vault_path=vault_path,
                        line=line_num,
                        role=f"{team} — {pending_role}".strip(" —"),
                        snippet=line,
                        section=section,
                    )
                )
            pending_role = None
            continue

        member = _MEMBER_LINE.match(line)
        if member and pending_role == "Member":
            chunk = member.group(1).strip()
            alias_match = _PAREN_ALIAS.match(chunk)
            if alias_match:
                name = _clean_person_name(alias_match.group(1))
            else:
                name = _clean_person_name(chunk.split("(")[0])
            if name and len(name) >= 2:
                role = team or section
                if "(" in chunk:
                    role = f"{role} — {chunk[chunk.find('(') + 1 :].rstrip(')')}".strip(" —")
                people.append(
                    _person_row(
                        name=name,
                        vault_path=vault_path,
                        line=line_num,
                        role=role,
                        snippet=chunk[:160],
                        section=section,
                    )
                )

    return people


def _person_row(
    *,
    name: str,
    vault_path: str,
    line: int,
    role: str,
    snippet: str,
    section: str,
) -> dict[str, Any]:
    return {
        "name": name,
        "vault_path": vault_path,
        "line": line,
        "role": role.strip(),
        "snippet": snippet.strip(),
        "section": section.strip(),
    }


def _dedupe_people(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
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
        key = normalize_person_key(str(row.get("name") or ""))
        if not key:
            continue
        prev = best.get(key)
        if prev is None or doc_rank(str(row.get("vault_path") or "")) < doc_rank(
            str(prev.get("vault_path") or "")
        ):
            best[key] = row
    return list(best.values())


def build_people_index(*, manifest: dict[str, Any] | None = None) -> dict[str, Any]:
    """Scan person KB docs in vault manifest → people_index.json."""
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
            rows.extend(_parse_people_from_body(body, vault_path=vault_path))
        except OSError:
            continue

    people: dict[str, dict[str, Any]] = {}
    aliases: dict[str, str] = {}
    for row in _dedupe_people(rows):
        key = normalize_person_key(str(row["name"]))
        people[key] = row
        parts = key.split()
        if parts:
            first = parts[0]
            if first not in aliases and first not in people:
                aliases[first] = key
        if len(parts) >= 2:
            last = parts[-1]
            if last not in aliases and last not in people:
                aliases[last] = key

    payload = {
        "updated_at": utc_now(),
        "count": len(people),
        "scanned_docs": scanned,
        "people": people,
        "aliases": aliases,
    }
    write_cache(CACHE_NAME, payload)
    return payload


def read_people_index() -> dict[str, Any]:
    return read_cache(CACHE_NAME) or {}


def _finalize_people_hits(hits: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from src.integrations.entity_overrides import apply_person_override

    seen: set[str] = set()
    out: list[dict[str, Any]] = []
    for row in hits:
        row_key = normalize_person_key(str(row.get("name") or ""))
        if row_key in seen:
            continue
        seen.add(row_key)
        out.append(apply_person_override(row, entity_key=row_key))
    return out


def lookup_people(name: str) -> list[dict[str, Any]]:
    """Resolve name against index — exact key, alias, or substring match."""
    key = normalize_person_key(name)
    if not key:
        return []

    index = read_people_index()
    people: dict[str, dict[str, Any]] = index.get("people") or {}
    aliases: dict[str, str] = index.get("aliases") or {}

    hits: list[dict[str, Any]] = []
    if key in people:
        return _finalize_people_hits([dict(people[key])])

    alias_key = aliases.get(key)
    if alias_key and alias_key in people:
        return _finalize_people_hits([dict(people[alias_key])])

    tokens = key.split()
    primary = tokens[0] if tokens else key
    alias_key = aliases.get(primary)
    if alias_key and alias_key in people:
        hits.append(dict(people[alias_key]))

    for person_key, row in people.items():
        if key in person_key or person_key in key:
            hits.append(dict(row))
        elif len(tokens) > 1 and all(t in person_key for t in tokens):
            hits.append(dict(row))

    return _finalize_people_hits(hits)


def write_graph_people_seeds(*, index: dict[str, Any] | None = None) -> Path | None:
    """Inject pseudo-headings for graphify — **Name:** lines → ATX headings."""
    index = index or read_people_index()
    people: dict[str, dict[str, Any]] = index.get("people") or {}
    if not people:
        return None

    vault_root = vault_root_path()
    dest = vault_root / _SEED_REL
    dest.parent.mkdir(parents=True, exist_ok=True)

    lines = [
        "---",
        "clio_mirror: false",
        "clio_graph_seed: true",
        f"synced_at: {utc_now()}",
        "---",
        "",
        "# Clio people graph seeds",
        "",
        "> Auto-generated on sync — pseudo-headings for graphify BFS.",
        "",
    ]
    for key in sorted(people.keys()):
        row = people[key]
        name = str(row.get("name") or key.title())
        role = str(row.get("role") or "").strip()
        source = str(row.get("vault_path") or "")
        snippet = str(row.get("snippet") or "").strip()
        lines.append(f"## {name}")
        if role:
            lines.append(f"Role: {role}")
        if source:
            lines.append(f"Source: `{source}`")
        if snippet:
            lines.append(snippet)
        lines.append("")

    dest.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return dest
