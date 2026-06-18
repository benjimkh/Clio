"""Bootstrap Clio vault for Obsidian Help conventions (non-destructive)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from src.config import PROJECT_ROOT, vault_root_path

_STARTER = PROJECT_ROOT / "config" / "obsidian" / "starter"
_MERGE_TYPES_KEYS = (
    "tags",
    "categories",
    "aliases",
    "cssclasses",
    "created",
    "published",
    "start",
    "end",
    "author",
    "director",
    "host",
    "guests",
    "genre",
    "related",
    "city",
    "neighborhood",
    "coordinates",
    "rating",
    "team",
    "topic",
    "source_repo",
    "source_path",
    "source_sha",
    "synced_at",
    "upstream_status",
    "upstream_removed_at",
    "clio_mirror",
)


def _copy_if_missing(src: Path, dest: Path) -> bool:
    if dest.is_file():
        return False
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return True


def _merge_types(starter: Path, dest: Path) -> bool:
    if not starter.is_file():
        return False
    try:
        starter_data = json.loads(starter.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if not isinstance(starter_data, dict):
        return False

    merged: dict[str, Any] = dict(starter_data)
    if dest.is_file():
        try:
            existing = json.loads(dest.read_text(encoding="utf-8"))
            if isinstance(existing, dict):
                merged = {**existing, **{k: starter_data[k] for k in _MERGE_TYPES_KEYS if k in starter_data}}
        except (OSError, json.JSONDecodeError):
            pass

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(merged, indent=2) + "\n", encoding="utf-8")
    return True


def bootstrap_obsidian_vault(*, vault_root: Path | None = None) -> dict[str, Any]:
    """
    Apply Obsidian starter config per https://obsidian.md/help/

    Never overwrites existing user settings — only seeds missing files and merges Clio property types.
    """
    vault = (vault_root or vault_root_path()).resolve()
    obsidian_dir = vault / ".obsidian"
    created: list[str] = []
    merged: list[str] = []

    if _STARTER.is_dir():
        for src in sorted(_STARTER.glob("*.json")):
            dest = obsidian_dir / src.name
            if src.name == "types.json":
                if _merge_types(src, dest):
                    merged.append(src.name)
            elif _copy_if_missing(src, dest):
                created.append(src.name)

    for folder in ("Templates", "Attachments", "Daily", "Categories", "References", "Clippings", "Notes"):
        (vault / folder).mkdir(parents=True, exist_ok=True)

    return {
        "vault": str(vault),
        "obsidian_dir": str(obsidian_dir),
        "created": created,
        "merged": merged,
        "templates": str(vault / "Templates"),
        "attachments": str(vault / "Attachments"),
    }
