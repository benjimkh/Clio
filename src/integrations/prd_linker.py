"""PRD ↔ codebase linker — suggest vault frontmatter from bake retrieval."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.backend_repos import list_backend_repos

_REPO_BACKTICK = re.compile(r"`([\w][\w.-]*/[\w][\w.-]*)`")

_SURFACE_NAMES = (
    ("Camila", re.compile(r"\bCamila\b")),
    ("Indra", re.compile(r"\bIndra\b")),
    ("KMP", re.compile(r"\b(?:Filmnet-)?KMP\b", re.I)),
    ("Carla", re.compile(r"\bCarla\b")),
    ("Anouk", re.compile(r"\bAnouk\b")),
    ("Anil", re.compile(r"\bAnil\b")),
)

_COMPETITOR_DOC_MARKERS = (
    ("Competitor-Gap-Analysis", "[[Competitor-Gap-Analysis]]"),
    ("Competitor-Recommendations", "[[Competitor-Recommendations]]"),
)


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for item in items:
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(item)
    return out


def _repos_from_text(text: str, *, backend_only: bool) -> list[str]:
    backend_ids = {repo.id.lower(): repo.id for repo in list_backend_repos()}
    found: list[str] = []
    for rid in _REPO_BACKTICK.findall(text or ""):
        low = rid.lower()
        if backend_only:
            if low in backend_ids:
                found.append(backend_ids[low])
        else:
            found.append(rid)
    return _dedupe(found)


def _surfaces_from_text(text: str) -> list[str]:
    found: list[str] = []
    for name, pattern in _SURFACE_NAMES:
        if pattern.search(text or ""):
            found.append(name)
    return _dedupe(found)


def _competitor_refs_from_query(query_result: dict[str, Any] | None, idea: str) -> list[str]:
    refs: list[str] = []
    idea_l = (idea or "").lower()
    for doc in (query_result or {}).get("documents") or []:
        vp = str(doc.get("vault_path") or "").replace("\\", "/")
        low = vp.lower()
        for marker, wikilink in _COMPETITOR_DOC_MARKERS:
            if marker.lower() in low:
                refs.append(wikilink)
        if "/competitors/" in low:
            stem = vp.rsplit("/", 1)[-1].replace(".md", "")
            if stem:
                refs.append(f"[[{stem}]]")
    if "shorts" in idea_l or "reels" in idea_l:
        refs.append("[[Competitor-Gap-Analysis#shorts]]")
    return _dedupe(refs)


def suggest_prd_link_metadata(
    idea: str,
    baked: str,
    *,
    query_result: dict[str, Any] | None = None,
) -> dict[str, list[str]]:
    """
    Auto-suggest PRD frontmatter lists:
    backend_repos, surfaces, competitor_refs.
    """
    combined = f"{idea}\n{baked}"
    backend_repos = _repos_from_text(combined, backend_only=True)
    surfaces = _surfaces_from_text(combined)
    competitor_refs = _competitor_refs_from_query(query_result, idea)

    return {
        "backend_repos": backend_repos,
        "surfaces": surfaces,
        "competitor_refs": competitor_refs,
    }
