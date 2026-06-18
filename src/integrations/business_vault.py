"""Write vault notes under References/Business/ (upsert, tier-1 + hooks)."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import append_audit
from src.integrations.vault_write_hooks import run_post_vault_write_hooks
from src.integrations.vault_writer import sha256_text, write_note

BUSINESS_PREFIX = "References/Business"


def business_vault_path(relative: str) -> str:
    rel = relative.lstrip("/")
    if rel.startswith(BUSINESS_PREFIX):
        return rel
    return f"{BUSINESS_PREFIX}/{rel}"


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-") or "note"


def build_business_note(
    body: str,
    *,
    title: str,
    topic: str = "business",
    tags: list[str] | None = None,
    metadata: dict[str, str] | None = None,
    metadata_lists: dict[str, list[str]] | None = None,
) -> str:
    synced = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    created = synced.split("T", 1)[0]
    tag_list = ["filmnet", "business", *(tags or [])]
    lines = [
        "---",
        "tags:",
        *[f"  - {t}" for t in tag_list],
        "categories:",
        "  - references",
        "  - business",
        f"aliases:",
        f'  - "{title}"',
        f"created: {created}",
        "cssclasses:",
        "  - clio-native",
        "  - business-intel",
        f"topic: {topic}",
        "source_repo: clio",
        f"synced_at: {synced}",
        "clio_mirror: false",
    ]
    for key, value in (metadata or {}).items():
        if value:
            lines.append(f"{key}: {value}")
    for key, values in (metadata_lists or {}).items():
        if not values:
            continue
        lines.append(f"{key}:")
        for value in values:
            if value:
                lines.append(f"  - {value}")
    lines.extend(["---", "", body.rstrip(), ""])
    return "\n".join(lines)


def write_business_note(
    relative: str,
    body: str,
    *,
    title: str,
    topic: str = "business",
    tags: list[str] | None = None,
    metadata: dict[str, str] | None = None,
    metadata_lists: dict[str, list[str]] | None = None,
    refresh_graphify: bool = False,
) -> dict[str, Any]:
    """Upsert a business intelligence note in the vault."""
    vault_relative = business_vault_path(relative)
    vault_root = vault_root_path()
    dest = vault_root / vault_relative
    note = build_business_note(
        body,
        title=title,
        topic=topic,
        tags=tags,
        metadata=metadata,
        metadata_lists=metadata_lists,
    )
    write_note(dest, note)
    result: dict[str, Any] = {
        "vault_path": vault_relative,
        "title": title,
        "sha256": sha256_text(note),
    }
    if refresh_graphify:
        hooks = run_post_vault_write_hooks(result, source="business_intel")
        result.update(hooks)
    append_audit("business_vault_write", vault_path=vault_relative, title=title[:80])
    return result


def read_business_notes(prefix: str = "") -> list[tuple[str, str]]:
    """Return (vault_relative, body) for markdown under References/Business/."""
    root = vault_root_path() / BUSINESS_PREFIX
    if not root.is_dir():
        return []
    base = root / prefix if prefix else root
    if not base.is_dir():
        return []
    out: list[tuple[str, str]] = []
    for path in sorted(base.rglob("*.md")):
        if path.name.lower() == "readme.md":
            continue
        rel = str(path.relative_to(vault_root_path()))
        try:
            out.append((rel, path.read_text(encoding="utf-8")))
        except OSError:
            continue
    return out


def slug_from_title(title: str) -> str:
    return _slug(title)[:80]
