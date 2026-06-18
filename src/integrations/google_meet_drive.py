"""Google Drive — Meet Recordings folder (read-only OAuth)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from src.config import DATA_DIR, cache_path, get_settings
from src.integrations.cache_store import read_cache, utc_now, write_cache
from src.integrations.meet_ingest import ingest_meet_recording, is_processed, parse_meet_title

SCOPES = (
    "https://www.googleapis.com/auth/drive.readonly",
    "https://www.googleapis.com/auth/calendar.readonly",
)
TOKEN_CACHE = "google_meet_token.json"
MEET_FOLDER_NAMES = ("Meet Recordings", "Recordings", "Google Meet Recordings")
_MEDIA_MIME = (
    "video/",
    "audio/",
    "application/vnd.google-apps.video",
)


class GoogleMeetError(RuntimeError):
    pass


def google_meet_available() -> bool:
    try:
        import google.oauth2.credentials  # noqa: F401
        import googleapiclient.discovery  # noqa: F401

        return True
    except ImportError:
        return False


def is_configured() -> bool:
    s = get_settings()
    return bool(s.clio_google_client_id.strip() and s.clio_google_client_secret.strip())


def token_path() -> Path:
    return cache_path(TOKEN_CACHE)


def is_connected() -> bool:
    return token_path().is_file()


def _load_token() -> dict[str, Any]:
    return read_cache(TOKEN_CACHE)


def _save_token(payload: dict[str, Any]) -> None:
    write_cache(TOKEN_CACHE, payload)


def status() -> dict[str, Any]:
    s = get_settings()
    pending: list[dict[str, Any]] = []
    upcoming: list[dict[str, Any]] = []
    cal = {"enabled": False, "needs_reauth": False, "calendar_id": s.clio_google_calendar_id.strip() or "primary"}
    meet_error: str | None = None
    if is_connected() and google_meet_available():
        try:
            from src.integrations.google_calendar import calendar_status, list_upcoming_meets

            cal = calendar_status()
            if cal.get("enabled"):
                try:
                    upcoming = list_upcoming_meets(limit=12)
                except GoogleMeetError as exc:
                    upcoming = []
                    meet_error = str(exc)
            pending = list_pending_recordings()
        except GoogleMeetError as exc:
            pending = []
            meet_error = str(exc)
        except Exception as exc:
            pending = []
            meet_error = str(exc)[:240]
    return {
        "available": google_meet_available(),
        "configured": is_configured(),
        "connected": is_connected(),
        "folder_id": s.clio_google_meet_folder_id.strip() or None,
        "calendar": cal,
        "upcoming": upcoming,
        "pending_count": len(pending),
        "pending": pending[:20],
        "error": meet_error,
    }


def run_oauth_flow(*, port: int = 8765) -> dict[str, Any]:
    """Interactive OAuth — run via ./run.sh meet-google-auth."""
    if not google_meet_available():
        raise GoogleMeetError("Install Google client: ./run.sh meet-install")
    if not is_configured():
        raise GoogleMeetError("Set CLIO_GOOGLE_CLIENT_ID and CLIO_GOOGLE_CLIENT_SECRET in .env")

    from google_auth_oauthlib.flow import InstalledAppFlow

    s = get_settings()
    client_config = {
        "installed": {
            "client_id": s.clio_google_client_id.strip(),
            "client_secret": s.clio_google_client_secret.strip(),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [f"http://localhost:{port}/"],
        }
    }
    flow = InstalledAppFlow.from_client_config(client_config, scopes=list(SCOPES))
    creds = flow.run_local_server(port=port, open_browser=True)
    payload = json.loads(creds.to_json())
    _save_token(payload)
    return {"ok": True, "connected": True}


def _credentials():
    if not google_meet_available():
        raise GoogleMeetError("Google API not installed")
    if not is_connected():
        raise GoogleMeetError("Not connected — run ./run.sh meet-google-auth")

    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials

    data = _load_token()
    creds = Credentials.from_authorized_user_info(data, scopes=list(SCOPES))
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
        _save_token(json.loads(creds.to_json()))
    return creds


def _drive_service():
    from googleapiclient.discovery import build

    return build("drive", "v3", credentials=_credentials(), cache_discovery=False)


def _find_folder_id(service) -> str:
    s = get_settings()
    explicit = s.clio_google_meet_folder_id.strip()
    if explicit:
        return explicit
    for name in MEET_FOLDER_NAMES:
        q = (
            "mimeType='application/vnd.google-apps.folder' and "
            f"name='{name}' and trashed=false"
        )
        resp = service.files().list(q=q, fields="files(id,name)", pageSize=5).execute()
        files = resp.get("files") or []
        if files:
            return str(files[0]["id"])
    raise GoogleMeetError(
        "Meet Recordings folder not found in Drive. "
        "Enable Meet recording (Workspace) or set CLIO_GOOGLE_MEET_FOLDER_ID."
    )


def list_pending_recordings(*, limit: int = 30) -> list[dict[str, Any]]:
    if not is_connected():
        return []
    service = _drive_service()
    folder_id = _find_folder_id(service)
    q = f"'{folder_id}' in parents and trashed=false"
    resp = (
        service.files()
        .list(
            q=q,
            fields="files(id,name,mimeType,createdTime,modifiedTime,size)",
            orderBy="createdTime desc",
            pageSize=limit,
        )
        .execute()
    )
    out: list[dict[str, Any]] = []
    for f in resp.get("files") or []:
        fid = str(f.get("id") or "")
        if not fid or is_processed(f"drive:{fid}"):
            continue
        mime = str(f.get("mimeType") or "")
        name = str(f.get("name") or "")
        suffix = Path(name).suffix.lower()
        if not (
            mime.startswith(_MEDIA_MIME)
            or suffix in {".mp4", ".webm", ".m4a", ".mp3", ".wav", ".vtt", ".mkv"}
        ):
            continue
        out.append(
            {
                "id": fid,
                "name": name,
                "mime_type": mime,
                "created": f.get("createdTime"),
                "size": f.get("size"),
            }
        )
    return out


def _download_drive_file(file_id: str, *, dest: Path) -> Path:
    service = _drive_service()
    meta = service.files().get(fileId=file_id, fields="name,mimeType").execute()
    mime = str(meta.get("mimeType") or "")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if mime.startswith("application/vnd.google-apps"):
        raise GoogleMeetError(f"Cannot download Google Docs type: {mime}")
    from googleapiclient.http import MediaIoBaseDownload
    import io

    request = service.files().get_media(fileId=file_id)
    with io.FileIO(dest, "wb") as fh:
        downloader = MediaIoBaseDownload(fh, request)
        done = False
        while not done:
            _, done = downloader.next_chunk()
    return dest


def ingest_drive_recording(file_id: str, *, also_daily: bool = True) -> dict[str, Any]:
    sid = f"drive:{file_id}"
    if is_processed(sid):
        raise ValueError(f"Already ingested: {file_id}")

    service = _drive_service()
    meta = service.files().get(fileId=file_id, fields="name,mimeType").execute()
    name = str(meta.get("name") or f"meet-{file_id}")

    staging = DATA_DIR / "cache" / "meet_staging"
    staging.mkdir(parents=True, exist_ok=True)
    safe_name = re.sub(r"[^\w.\-]+", "_", name)[:120]
    dest = staging / safe_name
    _download_drive_file(file_id, dest=dest)

    return ingest_meet_recording(
        dest,
        source_id=sid,
        title=parse_meet_title(name),
        also_daily=also_daily,
    )


def poll_drive_recordings(*, limit: int = 5, also_daily: bool = True) -> dict[str, Any]:
    """Ingest pending files from Drive Meet Recordings folder."""
    pending = list_pending_recordings(limit=limit)
    results: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    for item in pending:
        try:
            results.append(ingest_drive_recording(item["id"], also_daily=also_daily))
        except (GoogleMeetError, ValueError) as exc:
            errors.append({"id": item["id"], "name": item.get("name", ""), "error": str(exc)})
    return {
        "ingested": len(results),
        "errors": errors,
        "results": [{"vault_path": r.get("meeting", {}).get("vault_path"), "title": r.get("title")} for r in results],
    }


def poll_and_ingest(*, limit: int = 5, also_daily: bool = True) -> dict[str, Any]:
    calendar_poll: dict[str, Any] = {}
    try:
        from src.integrations.google_calendar import poll_after_ended_meetings

        calendar_poll = poll_after_ended_meetings(also_daily=also_daily)
    except GoogleMeetError:
        calendar_poll = {"skipped": True}

    drive = poll_drive_recordings(limit=limit, also_daily=also_daily)
    summary = {
        "polled_at": utc_now(),
        "ingested": drive["ingested"],
        "errors": drive["errors"],
        "results": drive["results"],
        "calendar_poll": calendar_poll,
    }
    write_cache("meet_poll_last.json", summary)
    return summary
