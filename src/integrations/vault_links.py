"""Vault link index — wikilinks + relative markdown paths."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath
from typing import Any

from src.config import vault_root_path

_SKIP_PARTS = frozenset({".obsidian", "graphify-out", ".git", "node_modules"})
_WIKI_SPLIT = re.compile(r"\[\[([^\]]+)\]\]")
_MD_LINK = re.compile(r"\[([^\]]*)\]\(([^)]+)\)")


def _iter_vault_md_paths() -> list[str]:
    root = vault_root_path()
    if not root.is_dir():
        return []
    out: list[str] = []
    for path in root.rglob("*.md"):
        rel = path.relative_to(root)
        if any(part in _SKIP_PARTS for part in rel.parts):
            continue
        out.append(str(rel).replace("\\", "/"))
    out.sort()
    return out


_VAULT_ROOT_PREFIXES = frozenset({"People", "Clio", "Daily", "Templates", "References", "Filmnet"})


def build_link_index() -> dict[str, Any]:
    paths = _iter_vault_md_paths()
    by_stem: dict[str, list[str]] = {}
    by_path_lower: dict[str, str] = {}

    for rel in paths:
        by_path_lower[rel.lower()] = rel
        stem = Path(rel).stem
        for key in {stem.lower(), stem.replace("_", " ").lower()}:
            bucket = by_stem.setdefault(key, [])
            if rel not in bucket:
                bucket.append(rel)
        # People/Farzan Dalaee.md → also index full display name
        if rel.startswith("People/"):
            display = stem.replace("_", " ").lower()
            bucket = by_stem.setdefault(display, [])
            if rel not in bucket:
                bucket.append(rel)

    return {
        "paths": paths,
        "by_stem": by_stem,
        "by_path_lower": by_path_lower,
        "count": len(paths),
    }


def _normalize_vault_path(raw: str) -> str:
    parts: list[str] = []
    for part in PurePosixPath(raw.replace("\\", "/")).parts:
        if part in ("", "."):
            continue
        if part == "..":
            if parts:
                parts.pop()
            continue
        parts.append(part)
    return "/".join(parts)


def _resolve_path_target(*, from_path: str, target: str, index: dict[str, Any]) -> str | None:
    t = target.strip().replace("\\", "/")
    if not t:
        return None
    if t.startswith("/"):
        t = t.lstrip("/")

    if not t.lower().endswith(".md"):
        t = f"{t}.md"

    if t.startswith(("http://", "https://", "mailto:")):
        return None

    by_path: dict[str, str] = index.get("by_path_lower") or {}

    # Vault-root paths: People/Farzan Dalaee, Clio/...
    root_candidate = _normalize_vault_path(t if t.lower().endswith(".md") else f"{t}.md")
    hit = by_path.get(root_candidate.lower())
    if hit:
        return hit
    if "/" in t and not t.startswith(".."):
        first = t.split("/", 1)[0]
        if first in _VAULT_ROOT_PREFIXES:
            return by_path.get(root_candidate.lower())

    from_dir = PurePosixPath(from_path.replace("\\", "/")).parent
    if "/" in t or t.startswith(".."):
        candidate = _normalize_vault_path(str(from_dir / t))
    else:
        candidate = _normalize_vault_path(str(from_dir / t))

    hit = by_path.get(candidate.lower())
    if hit:
        return hit

    # Filename-only relative link from same folder
    same_dir = _normalize_vault_path(str(from_dir / Path(candidate).name))
    return by_path.get(same_dir.lower())


def _resolve_stem_target(target: str, index: dict[str, Any]) -> str | None:
    key = target.strip().replace("_", " ").lower()
    if not key:
        return None
    matches: list[str] = list((index.get("by_stem") or {}).get(key) or [])
    if not matches and key.endswith(".md"):
        matches = list((index.get("by_stem") or {}).get(key[:-3].lower()) or [])
    if not matches:
        # Direct path without .md: Daily/2026-06-11
        by_path: dict[str, str] = index.get("by_path_lower") or {}
        path_try = f"{target.strip()}.md".lower()
        if path_try in by_path:
            return by_path[path_try]
        return None
    if len(matches) == 1:
        return matches[0]
    # Prefer vault root, then shortest path
    matches.sort(key=lambda p: (p.count("/"), len(p)))
    root_hits = [m for m in matches if "/" not in m]
    return root_hits[0] if root_hits else matches[0]


def resolve_vault_link(*, from_path: str, target: str, index: dict[str, Any] | None = None) -> str | None:
    """Resolve wikilink or relative .md target to vault_path."""
    idx = index if index is not None else build_link_index()
    raw = (target or "").strip()
    if not raw:
        return None
    if raw.startswith(("http://", "https://", "mailto:")):
        return None

    # Strip optional #heading
    hash_idx = raw.find("#")
    if hash_idx >= 0:
        raw = raw[:hash_idx].strip()

    if raw.lower().endswith(".md") or "/" in raw or raw.startswith(".."):
        return _resolve_path_target(from_path=from_path, target=raw, index=idx)
    return _resolve_stem_target(raw, idx)


def parse_wikilink(inner: str) -> tuple[str, str]:
    """Return (target, label)."""
    text = (inner or "").strip()
    pipe = text.find("|")
    if pipe >= 0:
        target = text[:pipe].strip()
        label = text[pipe + 1 :].strip() or target
    else:
        target = text
        label = text
    hash_idx = target.find("#")
    if hash_idx >= 0:
        label = label if pipe >= 0 else target[:hash_idx]
        target = target[:hash_idx].strip()
    return target, label
