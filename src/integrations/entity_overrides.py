"""Tier-2 entity overrides — user corrections until upstream docs are fixed (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.people_index import normalize_person_key

CACHE_NAME = "entity_overrides.json"


def read_overrides() -> dict[str, Any]:
    data = read_cache(CACHE_NAME)
    if not isinstance(data.get("entities"), dict):
        return {"entities": {}, "updated_at": None}
    return data


def _save(data: dict[str, Any]) -> None:
    data["updated_at"] = utc_now()
    write_cache(CACHE_NAME, data)


def get_override(entity_key: str) -> dict[str, Any] | None:
    key = normalize_person_key(entity_key)
    if not key:
        return None
    entities = read_overrides().get("entities") or {}
    row = entities.get(key)
    return dict(row) if row else None


def list_overrides() -> list[dict[str, Any]]:
    entities = read_overrides().get("entities") or {}
    return [dict(v, entity_key=k) for k, v in entities.items()]


def upsert_override(
    entity_key: str,
    *,
    name: str,
    corrects: str | None = None,
    vault_path: str | None = None,
    line: int | None = None,
    old_text: str | None = None,
    new_text: str | None = None,
    source: str = "user",
) -> dict[str, Any]:
    key = normalize_person_key(entity_key)
    if not key or not name.strip():
        raise ValueError("entity_key and name required")

    data = read_overrides()
    entities: dict[str, Any] = dict(data.get("entities") or {})
    row = {
        "name": name.strip(),
        "corrects": (corrects or "").strip() or None,
        "vault_path": vault_path,
        "line": line,
        "old_text": old_text,
        "new_text": new_text,
        "source": source,
        "at": utc_now(),
    }
    entities[key] = row
    data["entities"] = entities
    _save(data)
    return dict(row, entity_key=key)


def remove_override(entity_key: str) -> bool:
    key = normalize_person_key(entity_key)
    data = read_overrides()
    entities: dict[str, Any] = dict(data.get("entities") or {})
    if key not in entities:
        return False
    del entities[key]
    data["entities"] = entities
    _save(data)
    return True


def apply_person_override(row: dict[str, Any], entity_key: str | None = None) -> dict[str, Any]:
    """Merge override into a people-index row copy."""
    out = dict(row)
    key = normalize_person_key(entity_key or str(row.get("name") or ""))
    if not key:
        return out

    for probe in (key, normalize_person_key(str(row.get("name") or ""))):
        override = get_override(probe)
        if override:
            break
    else:
        override = None

    if not override:
        return out

    out["name"] = override.get("name") or out.get("name")
    out["override"] = True
    if override.get("corrects"):
        out["corrects"] = override["corrects"]
    return out


def expire_resolved_overrides() -> dict[str, Any]:
    """Drop overrides when vault no longer contains the wrong text (tier 4 / post-sync)."""
    from src.config import vault_root_path

    data = read_overrides()
    entities: dict[str, Any] = dict(data.get("entities") or {})
    removed: list[str] = []

    for key, row in list(entities.items()):
        vault_path = str(row.get("vault_path") or "")
        old_text = str(row.get("old_text") or "")
        new_text = str(row.get("new_text") or "")
        if not vault_path or not old_text or not new_text:
            continue
        path = vault_root_path() / vault_path
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except OSError:
            continue
        if old_text not in text and new_text in text:
            del entities[key]
            removed.append(key)

    if removed:
        data["entities"] = entities
        _save(data)
    return {"removed": removed, "remaining": len(entities)}
