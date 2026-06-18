"""Apply approved vault patches for entity corrections."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import append_audit, utc_now


def apply_vault_line_patch(
    *,
    vault_path: str,
    line: int,
    old_text: str,
    new_text: str,
) -> dict[str, Any]:
    path = vault_root_path() / vault_path
    if not path.is_file():
        raise ValueError(f"Vault file not found: {vault_path}")

    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    if line < 1 or line > len(lines):
        raise ValueError(f"Line out of range: {line}")

    idx = line - 1
    current = lines[idx].rstrip("\n\r")
    if current.strip() != old_text.strip() and old_text.strip() not in current:
        raise ValueError(f"Line {line} no longer matches expected text")

    suffix = lines[idx][len(current) :]
    if old_text.strip() == current.strip():
        lines[idx] = new_text + suffix
    else:
        lines[idx] = current.replace(old_text, new_text, 1) + suffix

    path.write_text("".join(lines), encoding="utf-8")
    append_audit("vault_entity_patch", vault_path=vault_path, line=line)

    from src.integrations.people_index import build_people_index
    from src.integrations.people_wikilinks import inject_people_wikilinks, write_people_vault_notes
    from src.integrations.entity_overrides import expire_resolved_overrides

    index = build_people_index()
    write_people_vault_notes(index=index)
    inject_people_wikilinks(index=index)
    expired = expire_resolved_overrides()

    return {
        "vault_path": vault_path,
        "line": line,
        "applied_at": utc_now(),
        "people_index": index.get("count", 0),
        "expired_overrides": expired.get("removed") or [],
    }
