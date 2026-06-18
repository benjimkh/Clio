"""Re-apply Obsidian-aligned frontmatter on mirrored vault notes."""

from __future__ import annotations

import json
import re

from src.config import vault_root_path
from src.integrations.cache_store import read_cache
from src.integrations.vault_browser import _split_vault_path
from src.integrations.vault_writer import build_note

_FRONTMATTER = re.compile(r"^---\s*\n.*?\n---\s*\n", re.DOTALL)


def refresh_vault_properties(*, only_missing: bool = True) -> dict:
    manifest = read_cache("doc_manifest.json") or {}
    files = manifest.get("files") or {}
    root = vault_root_path()
    updated = 0
    skipped = 0

    for meta in files.values():
        if not isinstance(meta, dict):
            continue
        if meta.get("upstream_status") == "removed":
            continue
        rel = str(meta.get("vault_path") or "")
        if not rel:
            continue
        path = root / rel
        if not path.is_file():
            skipped += 1
            continue
        text = path.read_text(encoding="utf-8")
        if only_missing and "clio_mirror:" in text:
            skipped += 1
            continue
        body = _FRONTMATTER.sub("", text).lstrip("\n")
        team, topic, _name = _split_vault_path(rel)
        note = build_note(
            body,
            team=team,
            topic=topic,
            source_repo=str(meta.get("source_repo") or "unknown"),
            source_path=str(meta.get("source_path") or ""),
            source_sha=str(meta.get("sha256") or meta.get("source_sha") or ""),
            upstream_status=str(meta.get("upstream_status") or "active"),
        )
        path.write_text(note, encoding="utf-8")
        updated += 1

    return {"updated": updated, "skipped": skipped, "total": len(files)}


def main() -> None:
    result = refresh_vault_properties()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
