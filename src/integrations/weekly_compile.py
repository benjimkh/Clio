"""Compile daily journals into weekly digest notes (fractal journaling)."""

from __future__ import annotations

import re
from datetime import date, datetime, timedelta, timezone
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import append_audit
from src.integrations.daily_highlights import extract_highlights_rules, update_daily_highlights
from src.integrations.daily_journal import ensure_daily_stub, journal_relative, today_iso
from src.integrations.vault_templates import (
    append_section_content,
    render_native_note,
    section_is_empty,
    section_user_content,
    slug_filename,
    vault_destination,
)
from src.integrations.vault_write_hooks import run_post_vault_write_hooks
from src.integrations.vault_writer import sha256_text, write_note


def _parse_day(value: str | None) -> date:
    if value:
        return date.fromisoformat(value.strip())
    return datetime.now(timezone.utc).date()


def iso_week_id(d: date) -> str:
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


def week_bounds(d: date) -> tuple[date, date]:
    monday = d - timedelta(days=d.weekday())
    sunday = monday + timedelta(days=6)
    return monday, sunday


def weekly_relative(*, week_id: str, year: int) -> str:
    title = f"Week {week_id}"
    return vault_destination("weekly", title=title, team="Weeklies", topic=str(year))


def list_journal_dates(monday: date, sunday: date) -> list[str]:
    root = vault_root_path()
    out: list[str] = []
    for i in range((sunday - monday).days + 1):
        day = monday + timedelta(days=i)
        iso = day.isoformat()
        if (root / journal_relative(iso)).is_file():
            out.append(iso)
    return out


def scan_week_journals(*, anchor: str | None = None) -> dict[str, Any]:
    anchor_date = _parse_day(anchor)
    monday, sunday = week_bounds(anchor_date)
    week_id = iso_week_id(anchor_date)
    year = monday.year
    rel = weekly_relative(week_id=week_id, year=year)
    root = vault_root_path()
    days = list_journal_dates(monday, sunday)
    return {
        "week_id": week_id,
        "year": year,
        "monday": monday.isoformat(),
        "sunday": sunday.isoformat(),
        "journal_days": days,
        "journal_count": len(days),
        "weekly_path": rel,
        "weekly_exists": (root / rel).is_file(),
    }


def _day_highlights(day: str, *, auto_extract: bool) -> str:
    path = vault_root_path() / journal_relative(day)
    note = path.read_text(encoding="utf-8")
    highlights = section_user_content(note, "Highlights")
    if highlights:
        return highlights
    if auto_extract:
        transcript = section_user_content(note, "Transcript")
        if transcript:
            return extract_highlights_rules(transcript, max_bullets=5)
    transcript = section_user_content(note, "Transcript")
    if transcript:
        line = transcript.splitlines()[0].strip()[:100]
        return f"- {line}…" if line else ""
    return ""


def _compile_highlights_body(days: list[str], *, auto_extract: bool) -> str:
    blocks: list[str] = []
    for day in days:
        ensure_daily_stub(date=day)
        content = _day_highlights(day, auto_extract=auto_extract)
        if not content:
            continue
        blocks.append(f"### [[{day}]]\n\n{content}")
    return "\n\n".join(blocks).strip()


def _compile_links_body(days: list[str]) -> str:
    return "\n".join(f"- [[{day}]]" for day in days)


def _set_section(note: str, heading: str, content: str) -> str:
    content = (content or "").strip()
    pattern = rf"(?ms)^## {re.escape(heading)}\s*\n.*?(?=^## |\Z)"
    block = f"## {heading}\n\n{content}\n"
    if re.search(rf"^## {re.escape(heading)}\s*$", note, re.MULTILINE | re.IGNORECASE):
        return re.sub(pattern, block, note, count=1)
    return append_section_content(note, heading, content)


def compile_weekly_digest(
    *,
    anchor: str | None = None,
    auto_extract_highlights: bool = True,
    append: bool = False,
    refresh: bool = False,
    refresh_graphify: bool = True,
) -> dict[str, Any]:
    """Create or update Filmnet/Weeklies/{year}/Week-YYYY-Www.md from daily journals."""
    anchor_date = _parse_day(anchor)
    monday, sunday = week_bounds(anchor_date)
    week_id = iso_week_id(anchor_date)
    year = monday.year
    days = list_journal_dates(monday, sunday)
    if not days:
        raise ValueError(f"No daily journals between {monday.isoformat()} and {sunday.isoformat()}.")

    if auto_extract_highlights:
        for day in days:
            path = vault_root_path() / journal_relative(day)
            note = path.read_text(encoding="utf-8")
            if section_is_empty(note, "Highlights") and section_user_content(note, "Transcript"):
                try:
                    update_daily_highlights(date=day, use_llm=False, replace=False)
                except ValueError:
                    pass

    highlights_body = _compile_highlights_body(days, auto_extract=auto_extract_highlights)
    links_body = _compile_links_body(days)
    user_body = f"## Highlights\n\n{highlights_body}\n\n## Links\n\n{links_body}\n"

    title = f"Week {week_id}"
    vault_relative = weekly_relative(week_id=week_id, year=year)
    dest = vault_root_path() / vault_relative
    existed = dest.is_file()
    note_at = datetime.combine(monday, datetime.min.time(), tzinfo=timezone.utc)

    if existed and refresh:
        existing = dest.read_text(encoding="utf-8")
        note = _set_section(existing, "Highlights", highlights_body)
        note = _set_section(note, "Links", links_body)
    elif existed and append:
        existing = dest.read_text(encoding="utf-8")
        note = append_section_content(existing, "Highlights", highlights_body)
        note = append_section_content(note, "Links", links_body)
    elif existed:
        raise ValueError(f"Weekly digest already exists: {vault_relative}")
    else:
        note = render_native_note(
            "weekly",
            title=title,
            user_body=user_body,
            team="Weeklies",
            topic=str(year),
            note_at=note_at,
        )

    write_note(dest, note)
    result = {
        "vault_path": vault_relative,
        "title": title,
        "week_id": week_id,
        "team": "Weeklies",
        "topic": str(year),
        "template": "weekly",
        "filename": slug_filename(title),
        "journal_days": days,
        "appended": existed and append,
        "refreshed": existed and refresh,
    }
    hooks = run_post_vault_write_hooks(result, source="weekly_compile", graphify=refresh_graphify)
    result.update(hooks)
    append_audit(
        "weekly_compile",
        vault_path=vault_relative,
        week_id=week_id,
        journal_days=len(days),
        graphify=hooks.get("graphify"),
    )
    return result
