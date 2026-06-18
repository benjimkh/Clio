"""JSON cache + audit log."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, cache_path


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def write_cache(name: str, payload: dict[str, Any]) -> Path:
    path = cache_path(name)
    payload.setdefault("updated_at", utc_now())
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def read_cache(name: str) -> dict[str, Any]:
    path = cache_path(name)
    if not path.is_file():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def append_audit(event: str, **fields: Any) -> None:
    row = {"ts": utc_now(), "event": event, **fields}
    path = DATA_DIR / "audit" / "actions.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(row, ensure_ascii=False) + "\n")
