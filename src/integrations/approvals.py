"""Approval queue — vault patches and other side effects."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import DATA_DIR

APPROVALS_DIR = DATA_DIR / "approvals"


def _path() -> Path:
    APPROVALS_DIR.mkdir(parents=True, exist_ok=True)
    return APPROVALS_DIR / "pending.json"


def _load() -> list[dict[str, Any]]:
    path = _path()
    if not path.exists():
        return []
    return json.loads(path.read_text(encoding="utf-8"))


def _save(rows: list[dict[str, Any]]) -> None:
    _path().write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")


def list_pending() -> list[dict[str, Any]]:
    return [r for r in _load() if r.get("status") == "pending"]


def get_draft(draft_id: str) -> dict[str, Any] | None:
    for row in _load():
        if row.get("id") == draft_id:
            return row
    return None


def queue_vault_patch(
    *,
    summary: str,
    vault_path: str,
    line: int,
    old_text: str,
    new_text: str,
    meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    row = {
        "id": uuid.uuid4().hex[:12],
        "kind": "vault_entity_patch",
        "status": "pending",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "summary": summary,
        "description": f"Line {line}:\n- {old_text}\n+ {new_text}",
        "labels": [],
        "meta": {
            "vault_path": vault_path,
            "line": line,
            "old_text": old_text,
            "new_text": new_text,
            **(meta or {}),
        },
    }
    rows = _load()
    rows.append(row)
    _save(rows)
    return row

def reject_draft(draft_id: str) -> bool:
    rows = _load()
    found = False
    for row in rows:
        if row.get("id") == draft_id:
            row["status"] = "rejected"
            found = True
    if found:
        _save(rows)
    return found


def approve_draft(draft_id: str) -> dict[str, Any]:
    rows = _load()
    draft = None
    for row in rows:
        if row.get("id") == draft_id and row.get("status") == "pending":
            draft = row
            break
    if not draft:
        raise ValueError(f"Pending draft not found: {draft_id}")

    kind = str(draft.get("kind") or "")
    if kind == "vault_entity_patch":
        meta = draft.get("meta") or {}
        from src.integrations.vault_entity_patch import apply_vault_line_patch

        result = apply_vault_line_patch(
            vault_path=str(meta.get("vault_path") or ""),
            line=int(meta.get("line") or 0),
            old_text=str(meta.get("old_text") or ""),
            new_text=str(meta.get("new_text") or ""),
        )
        for row in rows:
            if row.get("id") == draft_id:
                row["status"] = "approved"
                row["approved_at"] = datetime.now(timezone.utc).isoformat()
                row["result"] = result
        _save(rows)
        try:
            from src.integrations.agent_db import learn_from_approval

            learn_from_approval(draft)
        except Exception:
            pass
        return result

    raise ValueError(f"Unsupported approval kind: {kind}")
