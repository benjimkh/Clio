"""Write vault-native notes (tier-2) — chat, weeklies, manual."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import load_vault_map, vault_root_path
from src.integrations.cache_store import append_audit, read_cache, write_cache
from src.integrations.learned_convert import record_convert_preference
from src.integrations.vault_templates import render_native_note, slug_filename, vault_destination
from src.integrations.vault_write_hooks import run_post_vault_write_hooks
from src.integrations.vault_writer import sha256_text, write_note

_SAFE_FILENAME = re.compile(r"[^\w.\-]+", re.UNICODE)


def _register_manifest(vault_relative: str, *, team: str, topic: str, filename: str, sha: str) -> None:
    manifest = read_cache("doc_manifest.json") or {"files": {}}
    files = manifest.setdefault("files", {})
    key = f"clio|manual/chat/{filename}"
    files[key] = {
        "vault_path": vault_relative,
        "sha256": sha,
        "source_path": f"manual/chat/{filename}",
        "source_repo": "clio",
        "upstream_status": "active",
        "team": team,
        "topic": topic,
    }
    write_cache("doc_manifest.json", manifest)


def write_vault_native(
    *,
    title: str,
    body: str,
    team: str = "General",
    topic: str = "root",
    template: str = "mirror",
    from_convert: bool = False,
    translated: bool = False,
    refresh_graphify: bool = True,
) -> dict[str, Any]:
    """
    Create a vault-native note from vault/Templates/ (Steph Ango style).

    Does not overwrite an existing file — raises ValueError if path taken.
    """
    title = title.strip() or "Untitled note"
    template = (template or "mirror").lower()
    if template not in {"mirror", "weekly", "reference", "clipping", "meeting", "daily", "daily_journal"}:
        template = "mirror"

    if template == "daily_journal":
        from src.integrations.daily_journal import write_daily_journal

        return write_daily_journal(
            body=body,
            append=True,
            from_convert=from_convert,
            translated=translated,
            refresh_graphify=refresh_graphify,
        )

    if template == "weekly":
        team = "Weeklies" if team == "Weeklies" else team
        now = datetime.now(timezone.utc)
        if team == "Weeklies" and topic in {"", "root"}:
            topic = str(now.year)
    elif template == "daily":
        team = "General"
        topic = "dailies"
        now = datetime.now(timezone.utc)
        title = now.strftime("%Y-%m-%d")
    elif template == "reference":
        team = "General"
        topic = "references"
    elif template == "clipping":
        team = "General"
        topic = "clippings"
    elif template == "meeting":
        team = "General"
        topic = "meetings"

    filename = slug_filename(title) if template != "daily" else f"{title}.md"
    vault_relative = vault_destination(template, title=title, team=team, topic=topic)
    vault_root = vault_root_path()
    dest = vault_root / vault_relative
    if dest.is_file():
        raise ValueError(f"Note already exists: {vault_relative}")

    note = render_native_note(
        template,
        title=title,
        user_body=body,
        team=team,
        topic=topic,
    )
    write_note(dest, note)

    content_sha = sha256_text(note)
    _register_manifest(vault_relative, team=team, topic=topic, filename=filename, sha=content_sha)

    result = {
        "vault_path": vault_relative,
        "title": title,
        "team": team,
        "topic": topic,
        "template": template,
        "filename": filename,
    }

    if from_convert:
        record_convert_preference(
            title=title,
            body=note,
            team=team,
            topic=topic,
            template=template,
            translated=translated,
        )

    hooks = run_post_vault_write_hooks(result, source="vault_native", graphify=refresh_graphify)
    result.update(hooks)

    append_audit(
        "vault_native_write",
        vault_path=vault_relative,
        team=team,
        topic=topic,
        template=template,
        title=title[:80],
        from_convert=from_convert,
        graphify=hooks.get("graphify"),
    )
    return result
