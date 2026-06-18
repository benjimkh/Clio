"""Google Meet → vault: transcribe recordings into Meeting notes."""

from __future__ import annotations

import re
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from src.config import vault_root_path
from src.integrations.cache_store import append_audit, read_cache, write_cache
from src.integrations.daily_journal import ensure_daily_stub, today_iso, write_daily_journal
from src.integrations.transcribe_fa import TranscribeError, transcribe_fa
from src.integrations.vault_native import write_vault_native

_MANIFEST = "meet_ingest_manifest.json"
_VTT_TS = re.compile(
    r"(\d{2}:\d{2}:\d{2}[.,]\d{3}|\d{2}:\d{2}[.,]\d{3})\s*-->\s*"
    r"(\d{2}:\d{2}:\d{2}[.,]\d{3}|\d{2}:\d{2}[.,]\d{3})"
)
_DATE_IN_NAME = re.compile(r"(20\d{2}-\d{2}-\d{2})")


def _manifest() -> dict[str, Any]:
    data = read_cache(_MANIFEST)
    if not isinstance(data.get("files"), dict):
        data["files"] = {}
    return data


def _save_manifest(data: dict[str, Any]) -> None:
    write_cache(_MANIFEST, data)


def is_processed(source_id: str) -> bool:
    return source_id in (_manifest().get("files") or {})


def mark_processed(source_id: str, *, meta: dict[str, Any]) -> None:
    data = _manifest()
    files = data.setdefault("files", {})
    files[source_id] = {**meta, "processed_at": datetime.now(timezone.utc).isoformat()}
    _save_manifest(data)


def parse_meet_title(path: Path | str, *, fallback: str = "Google Meet") -> str:
    stem = Path(path).stem
    stem = re.sub(r"^Meet\s+Recording\s*-?\s*", "", stem, flags=re.I).strip()
    stem = re.sub(r"\s*\(?\s*20\d{2}-\d{2}-\d{2}.*\)?\s*$", "", stem).strip()
    return stem or fallback


def parse_meet_date(path: Path | str) -> str:
    name = Path(path).name
    m = _DATE_IN_NAME.search(name)
    if m:
        return m.group(1)
    ts = Path(path).stat().st_mtime if Path(path).is_file() else None
    if ts:
        return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
    return today_iso()


def parse_vtt(text: str) -> str:
    """Plain text from WebVTT / Meet transcript export."""
    lines: list[str] = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line or line.upper().startswith("WEBVTT"):
            continue
        if _VTT_TS.match(line):
            continue
        if line.isdigit():
            continue
        lines.append(line)
    # De-dupe consecutive identical captions
    out: list[str] = []
    for line in lines:
        if not out or out[-1] != line:
            out.append(line)
    return "\n".join(out).strip()


def _archive_media(src: Path, *, meet_date: str) -> str | None:
    """Copy source media to vault/Attachments/Meet/ (optional archive)."""
    if not src.is_file():
        return None
    dest_dir = vault_root_path() / "Attachments" / "Meet" / meet_date
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / src.name
    if not dest.is_file():
        shutil.copy2(src, dest)
    return str(dest.relative_to(vault_root_path())).replace("\\", "/")


def ingest_meet_recording(
    media_path: Path | str,
    *,
    source_id: str | None = None,
    title: str | None = None,
    meet_date: str | None = None,
    transcript_path: Path | str | None = None,
    also_daily: bool = True,
    refresh_graphify: bool = True,
) -> dict[str, Any]:
    """
    Transcribe Meet audio/video (or use .vtt) → Meeting.md at vault root + daily link.
    """
    media = Path(media_path).expanduser()
    if not media.is_file():
        raise ValueError(f"Recording not found: {media}")

    sid = source_id or f"local:{media.resolve()}"
    if is_processed(sid):
        existing = (_manifest().get("files") or {}).get(sid) or {}
        raise ValueError(f"Already processed: {existing.get('vault_path', sid)}")

    day = (meet_date or parse_meet_date(media)).strip()
    meet_title = (title or parse_meet_title(media)).strip() or "Google Meet"
    note_title = f"{meet_title} — {day}"

    transcript = ""
    transcript_source = "none"
    vtt_path = Path(transcript_path).expanduser() if transcript_path else None
    if vtt_path and vtt_path.is_file():
        transcript = parse_vtt(vtt_path.read_text(encoding="utf-8", errors="replace"))
        transcript_source = "vtt"
    elif media.suffix.lower() in {".vtt", ".sbv"}:
        transcript = parse_vtt(media.read_text(encoding="utf-8", errors="replace"))
        transcript_source = "vtt"

    if not transcript:
        try:
            tr = transcribe_fa(media, source_name=media.name)
            transcript = (tr.get("text") or "").strip()
            transcript_source = f"whisper:{tr.get('model', 'local')}"
        except TranscribeError as exc:
            raise ValueError(str(exc)) from exc

    if not transcript:
        raise ValueError("No transcript — empty recording or unsupported format.")

    ensure_daily_stub(date=day)
    body = f"Google Meet recording · source `{media.name}`\n\n{transcript}"
    meeting = write_vault_native(
        title=note_title,
        body=body,
        team="General",
        topic="meetings",
        template="meeting",
        from_convert=True,
        refresh_graphify=refresh_graphify,
    )

    daily_result: dict[str, Any] | None = None
    if also_daily:
        try:
            daily_result = write_daily_journal(
                body=f"**{meet_title}** (Meet recording)\n\n{transcript}",
                date=day,
                append=True,
                from_convert=True,
                refresh_graphify=False,
                auto_highlights=True,
                auto_weekly=True,
            )
        except ValueError:
            daily_result = None

    archive_rel = _archive_media(media, meet_date=day)
    mark_processed(
        sid,
        meta={
            "vault_path": meeting.get("vault_path"),
            "title": note_title,
            "meet_date": day,
            "source_name": media.name,
            "transcript_source": transcript_source,
            "archive_path": archive_rel,
        },
    )
    append_audit(
        "meet_ingest",
        source_id=sid,
        vault_path=meeting.get("vault_path"),
        meet_date=day,
        transcript_source=transcript_source,
    )

    return {
        "ok": True,
        "meeting": meeting,
        "daily": daily_result,
        "transcript_source": transcript_source,
        "meet_date": day,
        "title": note_title,
        "archive_path": archive_rel,
        "source_id": sid,
    }
