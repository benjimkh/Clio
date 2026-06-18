"""Google Calendar — upcoming Meet events (read-only OAuth)."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo

from src.config import get_settings
from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.google_meet_drive import (
    GoogleMeetError,
    google_meet_available,
    is_connected,
    poll_drive_recordings,
)

_WATCH_CACHE = "meet_calendar_watch.json"
_MEET_URL_RE = re.compile(r"https://meet\.google\.com/[a-z\-]+", re.I)


def _calendar_service():
    from googleapiclient.discovery import build

    from src.integrations.google_meet_drive import _credentials

    return build("calendar", "v3", credentials=_credentials(), cache_discovery=False)


def has_calendar_scope() -> bool:
    if not is_connected():
        return False
    from src.integrations.google_meet_drive import _load_token

    scopes = _load_token().get("scopes") or []
    if isinstance(scopes, str):
        scopes = scopes.split()
    return "https://www.googleapis.com/auth/calendar.readonly" in scopes


def calendar_status() -> dict[str, Any]:
    return {
        "enabled": has_calendar_scope(),
        "calendar_id": get_settings().clio_google_calendar_id.strip() or "primary",
        "needs_reauth": is_connected() and not has_calendar_scope(),
    }


def extract_meet_url(event: dict[str, Any]) -> str | None:
    hangout = str(event.get("hangoutLink") or "").strip()
    if hangout.startswith("http"):
        return hangout

    conf = event.get("conferenceData") or {}
    for ep in conf.get("entryPoints") or []:
        if str(ep.get("entryPointType") or "").lower() == "video":
            uri = str(ep.get("uri") or "").strip()
            if uri.startswith("http"):
                return uri

    for field in ("location", "description"):
        text = str(event.get(field) or "")
        m = _MEET_URL_RE.search(text)
        if m:
            return m.group(0)
    return None


def _parse_event_time(raw: str | None, *, tz_name: str) -> datetime | None:
    if not raw:
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=ZoneInfo(tz_name))
    return dt.astimezone(timezone.utc)


def _format_event(event: dict[str, Any]) -> dict[str, Any] | None:
    meet_url = extract_meet_url(event)
    if not meet_url:
        return None

    s = get_settings()
    tz_name = s.timezone or "UTC"
    start = _parse_event_time((event.get("start") or {}).get("dateTime"), tz_name=tz_name)
    end = _parse_event_time((event.get("end") or {}).get("dateTime"), tz_name=tz_name)
    if not start:
        return None

    now = datetime.now(timezone.utc)
    status = "upcoming"
    if end and end <= now:
        status = "ended"
    elif start <= now and (not end or end > now):
        status = "live"

    return {
        "id": str(event.get("id") or ""),
        "title": str(event.get("summary") or "Google Meet"),
        "start": start.isoformat(),
        "end": end.isoformat() if end else None,
        "meet_url": meet_url,
        "status": status,
        "organizer": (event.get("organizer") or {}).get("email"),
        "html_link": event.get("htmlLink"),
    }


def list_meet_events(
    *,
    time_min: datetime | None = None,
    time_max: datetime | None = None,
    limit: int = 30,
) -> list[dict[str, Any]]:
    if not google_meet_available():
        raise GoogleMeetError("Google API not installed — run ./run.sh meet-install")
    if not is_connected():
        raise GoogleMeetError("Not connected — run ./run.sh meet-google-auth")
    if not has_calendar_scope():
        raise GoogleMeetError(
            "Calendar scope missing — re-run ./run.sh meet-google-auth to grant Calendar access"
        )

    s = get_settings()
    cal_id = s.clio_google_calendar_id.strip() or "primary"
    now = datetime.now(timezone.utc)
    t_min = time_min or (now - timedelta(hours=6))
    t_max = time_max or (now + timedelta(days=s.clio_meet_calendar_days))

    service = _calendar_service()
    resp = (
        service.events()
        .list(
            calendarId=cal_id,
            timeMin=t_min.isoformat().replace("+00:00", "Z"),
            timeMax=t_max.isoformat().replace("+00:00", "Z"),
            maxResults=min(limit * 3, 100),
            singleEvents=True,
            orderBy="startTime",
        )
        .execute()
    )

    out: list[dict[str, Any]] = []
    for raw in resp.get("items") or []:
        item = _format_event(raw)
        if item:
            out.append(item)
        if len(out) >= limit:
            break
    return out


def list_upcoming_meets(*, limit: int = 15) -> list[dict[str, Any]]:
    now = datetime.now(timezone.utc)
    events = list_meet_events(time_min=now - timedelta(minutes=5), limit=limit)
    return [e for e in events if e.get("status") in {"upcoming", "live"}]


def list_recently_ended_meets(*, within_hours: int = 24) -> list[dict[str, Any]]:
    now = datetime.now(timezone.utc)
    events = list_meet_events(
        time_min=now - timedelta(hours=within_hours),
        time_max=now + timedelta(minutes=1),
        limit=30,
    )
    return [e for e in events if e.get("status") == "ended"]


def _watch_state() -> dict[str, Any]:
    data = read_cache(_WATCH_CACHE)
    if not isinstance(data.get("events"), dict):
        data["events"] = {}
    return data


def poll_after_ended_meetings(*, also_daily: bool = True) -> dict[str, Any]:
    """
    Tier-1: for calendar Meet events that ended recently, poll Drive once each.
    Does not join Meet — waits for host recording to appear in Drive.
    """
    if not has_calendar_scope():
        return {"skipped": True, "reason": "calendar_scope_missing"}

    s = get_settings()
    buffer = max(0, int(s.clio_meet_post_meeting_buffer_min))
    now = datetime.now(timezone.utc)
    watch = _watch_state()
    polled: list[dict[str, Any]] = []
    skipped: list[str] = []

    for event in list_recently_ended_meets(within_hours=24):
        eid = event.get("id") or ""
        if not eid:
            continue
        end_raw = event.get("end")
        if not end_raw:
            continue
        try:
            end_dt = datetime.fromisoformat(str(end_raw))
        except ValueError:
            continue
        if end_dt + timedelta(minutes=buffer) > now:
            skipped.append(eid)
            continue

        prev = (watch.get("events") or {}).get(eid) or {}
        if prev.get("polled_at"):
            continue

        try:
            result = poll_drive_recordings(limit=3, also_daily=also_daily)
        except GoogleMeetError as exc:
            watch.setdefault("events", {})[eid] = {
                "title": event.get("title"),
                "error": str(exc),
                "checked_at": utc_now(),
            }
            continue

        watch.setdefault("events", {})[eid] = {
            "title": event.get("title"),
            "polled_at": utc_now(),
            "ingested": result.get("ingested", 0),
        }
        polled.append(
            {
                "event_id": eid,
                "title": event.get("title"),
                "ingested": result.get("ingested", 0),
            }
        )

    write_cache(_WATCH_CACHE, watch)
    return {"polled_events": polled, "waiting_buffer": skipped, "updated_at": utc_now()}
