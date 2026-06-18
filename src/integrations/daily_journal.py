"""Daily journal — root prose + Daily/YYYY-MM-DD stub (Steph Ango fractal journaling)."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import append_audit
from src.integrations.learned_convert import record_convert_preference
from src.integrations.vault_templates import append_section_content, render_native_note
from src.integrations.vault_write_hooks import run_post_vault_write_hooks
from src.integrations.vault_writer import sha256_text, write_note


def today_iso(*, tz: timezone | None = None) -> str:
    tz = tz or timezone.utc
    return datetime.now(tz).strftime("%Y-%m-%d")


def daily_stub_relative(date: str) -> str:
    return f"Daily/{date}.md"


def journal_relative(date: str) -> str:
    return f"{date}-journal.md"


def daily_status(*, date: str | None = None) -> dict[str, Any]:
    day = (date or today_iso()).strip()
    root = vault_root_path()
    stub = root / daily_stub_relative(day)
    journal = root / journal_relative(day)
    return {
        "date": day,
        "stub_path": daily_stub_relative(day),
        "journal_path": journal_relative(day),
        "stub_exists": stub.is_file(),
        "journal_exists": journal.is_file(),
    }


def ensure_daily_stub(*, date: str) -> str:
    """Create Daily/YYYY-MM-DD.md link stub if missing."""
    rel = daily_stub_relative(date)
    dest = vault_root_path() / rel
    if dest.is_file():
        return rel
    note = render_native_note(
        "daily",
        title=date,
        user_body="",
        team="General",
        topic="dailies",
    )
    write_note(dest, note)
    return rel


def _timestamp_block(body: str, *, when: datetime | None = None) -> str:
    when = when or datetime.now()
    stamp = when.strftime("%H:%M")
    return f"### {stamp}\n\n{body.strip()}\n"


def write_daily_journal(
    *,
    body: str,
    date: str | None = None,
    append: bool = True,
    from_convert: bool = False,
    translated: bool = False,
    refresh_graphify: bool = True,
    auto_highlights: bool = True,
    highlights_use_llm: bool = False,
    auto_weekly: bool = True,
) -> dict[str, Any]:
    """Write or append today's daily journal at vault root; ensure Daily stub exists."""
    text = (body or "").strip()
    if not text:
        raise ValueError("Body required")

    day = (date or today_iso()).strip()
    team = "General"
    topic = "dailies"
    template = "daily_journal"
    vault_relative = journal_relative(day)
    vault_root = vault_root_path()
    dest = vault_root / vault_relative

    stub_path = ensure_daily_stub(date=day)
    block = _timestamp_block(text)

    if dest.is_file() and append:
        existing = dest.read_text(encoding="utf-8")
        note = append_section_content(existing, "Transcript", block)
        write_note(dest, note)
        appended = True
    elif dest.is_file():
        raise ValueError(f"Daily journal already exists: {vault_relative}")
    else:
        note = render_native_note(
            template,
            title=day,
            user_body=block,
            team=team,
            topic=topic,
        )
        write_note(dest, note)
        appended = False

    content_sha = sha256_text(note)
    filename = f"{day}-journal.md"

    result = {
        "vault_path": vault_relative,
        "title": day,
        "team": team,
        "topic": topic,
        "template": template,
        "filename": filename,
        "daily_stub": stub_path,
        "appended": appended,
    }

    if from_convert:
        record_convert_preference(
            title=day,
            body=note,
            team=team,
            topic=topic,
            template=template,
            translated=translated,
        )

    hooks = run_post_vault_write_hooks(result, source="daily_journal", graphify=refresh_graphify)
    result.update(hooks)

    append_audit(
        "daily_journal_write",
        vault_path=vault_relative,
        daily_stub=stub_path,
        team=team,
        topic=topic,
        appended=appended,
        graphify=hooks.get("graphify"),
    )

    if auto_highlights:
        from src.integrations.daily_highlights import update_daily_highlights

        try:
            hl = update_daily_highlights(
                date=day,
                use_llm=highlights_use_llm,
                replace=False,
            )
            result["highlights"] = {"ok": True, **hl}
        except ValueError as exc:
            result["highlights"] = {"ok": False, "error": str(exc)}

    if auto_weekly:
        from src.integrations.weekly_compile import compile_weekly_digest

        try:
            wk = compile_weekly_digest(
                anchor=day,
                auto_extract_highlights=False,
                refresh=True,
                refresh_graphify=False,
            )
            result["weekly"] = {"ok": True, **wk}
        except ValueError as exc:
            result["weekly"] = {"ok": False, "error": str(exc)}

    return result
