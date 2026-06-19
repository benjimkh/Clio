"""Clio dashboard — sync, vault, graphify, chat."""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from src.integrations.unified_chat import handle_dashboard_chat
from src.config import corpus_path, get_settings, graphify_graph_path, load_vault_map, vault_root_path
from src.integrations.cache_store import append_audit, read_cache
from src.integrations.doc_sync import sync_all
from src.integrations.approvals import approve_draft, list_pending, reject_draft
from src.integrations.graphify_bridge import GraphifyError, graphify_update, is_available as graphify_is_available
from src.integrations.query_log import read_query_log
from src.integrations.graphify_stats import get_graph_stats
from src.integrations.daily_highlights import update_daily_highlights
from src.integrations.daily_journal import daily_status, write_daily_journal
from src.integrations.obsidian_open import open_obsidian_vault
from src.integrations.weekly_compile import compile_weekly_digest, scan_week_journals
from src.integrations.token_usage import get_usage_summary
from src.integrations.agent_status import get_agents_status
from src.integrations.query_chat import handle_query_message
from src.integrations.hermes_kanban import (
    KanbanError,
    board_stats,
    complete_tasks,
    get_assignee_labels,
    get_team_assignees,
    list_tasks,
)
from src.integrations.kanban_chat import try_handle_kanban_chat
from src.integrations.external_access_log import (
    intake_access_summary,
    log_external_access,
    read_external_access_log,
    resolve_external_agent,
)
from src.integrations.vault_browser import vault_read_doc, vault_search, vault_tree
from src.integrations.vault_links import build_link_index
from src.integrations.lmstudio import LMStudioError
from src.integrations.lmstudio_clio import ensure_clio_synth_model, synth_model_loaded
from src.integrations.vault_convert_pipeline import run_convert_pipeline
from src.integrations.vault_convert_translate import translate_document
from src.integrations.transcribe_fa import (
    ALLOWED_AUDIO_SUFFIXES,
    TranscribeError,
    is_available as transcribe_is_available,
    model_is_loaded as transcribe_model_is_loaded,
    transcribe_fa,
)
from src.integrations.google_meet_drive import (
    GoogleMeetError,
    ingest_drive_recording,
    poll_and_ingest,
    status as meet_status,
)
from src.integrations.google_calendar import list_meet_events
from src.integrations.meet_ingest import ingest_meet_recording
from src.integrations.vault_native import write_vault_native

ALLOWED_MEET_SUFFIXES = ALLOWED_AUDIO_SUFFIXES | frozenset({".vtt", ".sbv", ".mkv", ".mov"})

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def _dashboard_lifespan(_app: FastAPI):
    settings = get_settings()
    if settings.clio_synth_auto_load:
        import threading

        from src.integrations.lmstudio_clio import ensure_clio_synth_model

        threading.Thread(target=ensure_clio_synth_model, kwargs={}, daemon=True).start()
    yield


app = FastAPI(title="Clio", version="0.1.0", lifespan=_dashboard_lifespan)


def _safe_agent_db() -> dict[str, Any]:
    try:
        from src.integrations.agent_db import memory_bootstrap

        return memory_bootstrap()
    except Exception:
        return {"stats": {}, "glossary": [], "memory": []}


@app.get("/api/memory")
def api_memory() -> dict[str, Any]:
    return _safe_agent_db()


class ChatRequest(BaseModel):
    message: str
    history: list[dict[str, str]] = []
    session_id: str | None = None
    mode: str | None = None  # ops | consult


class ChatResponse(BaseModel):
    reply: str
    agent: str = "orchestrator"
    route: str = "local"
    query_result: dict[str, Any] | None = None
    session_id: str | None = None
    synthesized: bool = False
    usage: dict[str, Any] | None = None
    wireframe_assets: list[dict[str, str]] | None = None


class GraphQueryRequest(BaseModel):
    question: str
    budget: int = 1500
    synthesize: bool = True
    session_id: str | None = None


class VaultWriteRequest(BaseModel):
    title: str
    body: str
    team: str = "General"
    topic: str = "root"
    template: str = "mirror"
    from_convert: bool = False
    translated: bool = False
    append: bool = True
    auto_highlights: bool = True
    highlights_use_llm: bool = False
    auto_weekly: bool = True


class VaultConvertPlanRequest(BaseModel):
    raw: str
    answers: dict[str, str] = {}


class VaultConvertTranslateRequest(BaseModel):
    raw: str


class DailyHighlightsRequest(BaseModel):
    date: str = ""
    use_llm: bool = False
    replace: bool = False


class WeeklyCompileRequest(BaseModel):
    anchor: str = ""
    auto_extract_highlights: bool = True
    append: bool = False
    refresh: bool = True


class MeetPollRequest(BaseModel):
    limit: int = 5
    also_daily: bool = True


class MeetDriveIngestRequest(BaseModel):
    file_id: str
    also_daily: bool = True


class ModelPinRequest(BaseModel):
    provider: str
    model: str


@app.get("/api/ping")
def api_ping() -> dict[str, str]:
    return {"ok": "true"}


@app.get("/api/runtime/model-pin")
def api_runtime_model_pin_get() -> dict[str, Any]:
    from src.integrations.clio_model_prefs import model_pin_status

    return {"ok": True, **model_pin_status()}


@app.post("/api/runtime/model-pin")
def api_runtime_model_pin_post(body: ModelPinRequest) -> dict[str, Any]:
    from src.integrations.clio_model_prefs import model_pin_status, write_runtime_pin

    provider = (body.provider or "").strip()
    model = (body.model or "").strip()
    if not provider or not model:
        raise HTTPException(status_code=400, detail="provider and model are required")
    write_runtime_pin(provider=provider, model=model)
    return {"ok": True, **model_pin_status()}


@app.get("/api/health")
def api_health() -> dict[str, Any]:
    overview = read_cache("sync_overview.json")
    settings = get_settings()
    synth_loaded = synth_model_loaded(model_id=settings.lmstudio_model_9b)
    meet: dict[str, Any] = {"available": False, "error": None}
    try:
        meet = meet_status()
    except Exception as exc:
        meet = {"available": False, "error": str(exc)[:240]}
    from src.integrations.clio_model_prefs import model_pin_status

    return {
        "ok": bool(overview.get("last_sync")) and not (overview.get("errors") or []),
        "last_sync": overview.get("last_sync"),
        "sync_errors": overview.get("errors") or [],
        "graphify_error": overview.get("graphify_error"),
        "vault_root": str(vault_root_path()),
        "corpus_path": str(corpus_path()),
        "graphify": graphify_is_available(),
        "graph_path": str(graphify_graph_path()) if graphify_is_available() else None,
        "transcribe_fa": transcribe_is_available(),
        "transcribe_model": settings.clio_transcribe_model,
        "transcribe_model_loaded": transcribe_model_is_loaded() if transcribe_is_available() else False,
        "synth_model": settings.lmstudio_model_9b,
        "synth_model_loaded": synth_loaded,
        "model_pin": model_pin_status(),
        "meet": meet,
        "dashboard_port": settings.clio_dashboard_port,
    }


@app.post("/api/lmstudio/synth-load")
def api_lmstudio_synth_load() -> dict[str, Any]:
    """On-demand Clio synth model load (tier-1 shell — unloads other LLMs when configured)."""
    return ensure_clio_synth_model(force=True)


@app.get("/api/overview")
def api_overview() -> dict[str, Any]:
    o = read_cache("sync_overview.json")
    if not o:
        return {"hint": "Run ./run.sh sync-docs"}
    return o


@app.get("/api/query-log")
def api_query_log(*, limit: int = 20) -> dict[str, Any]:
    capped = max(1, min(limit, 50))
    entries = read_query_log(limit=capped)
    return {"entries": entries, "count": len(entries)}


@app.get("/api/approvals")
def api_approvals() -> dict[str, Any]:
    pending = list_pending()
    return {"pending": pending, "count": len(pending)}


@app.post("/api/approvals/{draft_id}/approve")
def api_approvals_approve(draft_id: str) -> dict[str, Any]:
    try:
        return approve_draft(draft_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/approvals/{draft_id}/reject")
def api_approvals_reject(draft_id: str) -> dict[str, Any]:
    if not reject_draft(draft_id):
        raise HTTPException(404, "Draft not found")
    return {"ok": True, "id": draft_id}


@app.get("/api/repos")
def api_repos() -> dict[str, Any]:
    cfg = load_vault_map()
    manifest = read_cache("doc_manifest.json")
    files = manifest.get("files") or {}
    repos_out = []
    for repo in cfg.get("repos") or []:
        rid = str(repo.get("id") or "")
        count = sum(1 for k in files if k.startswith(f"{rid}|"))
        repos_out.append(
            {
                "id": rid,
                "path": repo.get("path"),
                "watch_globs": repo.get("watch_globs"),
                "manifest_count": count,
            }
        )
    return {"repos": repos_out, "teams": cfg.get("teams") or []}


@app.get("/api/vault/recent")
def api_vault_recent() -> dict[str, Any]:
    manifest = read_cache("doc_manifest.json")
    files = list((manifest.get("files") or {}).values())
    files.sort(key=lambda x: str(x.get("synced_at") or x.get("vault_path") or ""), reverse=True)
    return {"files": files[:40]}


@app.get("/api/vault/tree")
def api_vault_tree() -> dict[str, Any]:
    return vault_tree()


@app.get("/api/vault/link-index")
def api_vault_link_index() -> dict[str, Any]:
    return build_link_index()


def _agent_from_request(request: Request, agent: str | None) -> str:
    header = request.headers.get("X-Filmnet-Agent") or request.headers.get("X-Clio-Agent")
    return resolve_external_agent(query_agent=agent, header_agent=header)


def _parse_graphify_param(value: str | None) -> bool | None:
    """None = follow CLIO_VAULT_SEARCH_GRAPHIFY env; False/True = per-request override."""
    if value is None:
        return None
    token = value.strip().lower()
    if token in ("0", "false", "no", "off"):
        return False
    if token in ("1", "true", "yes", "on"):
        return True
    return None


@app.get("/api/vault/search")
def api_vault_search(
    request: Request,
    q: str = "",
    team: str | None = None,
    topic: str | None = None,
    limit: int = 50,
    agent: str | None = None,
    graphify: str | None = None,
    graphify_budget: int | None = None,
) -> dict[str, Any]:
    agent_id = _agent_from_request(request, agent)
    graphify_flag = _parse_graphify_param(graphify)
    budget = graphify_budget if (graphify_budget or 0) > 0 else None
    try:
        result = vault_search(
            q,
            team=team,
            topic=topic,
            limit=limit,
            graphify=graphify_flag,
            graphify_budget=budget,
        )
    except Exception as exc:
        log_external_access(
            agent=agent_id,
            endpoint="search",
            query=q,
            team=team,
            result_count=0,
            ok=False,
            client_host=request.client.host if request.client else None,
            error=str(exc),
        )
        raise
    log_external_access(
        agent=agent_id,
        endpoint="search",
        query=q,
        team=team,
        result_count=int(result.get("count") or len(result.get("results") or [])),
        ok=True,
        client_host=request.client.host if request.client else None,
    )
    return result


@app.get("/api/vault/doc")
def api_vault_doc(request: Request, path: str, agent: str | None = None) -> dict[str, Any]:
    rel = (path or "").strip()
    if not rel:
        raise HTTPException(400, "Missing path")
    agent_id = _agent_from_request(request, agent)
    try:
        doc = vault_read_doc(rel)
    except FileNotFoundError as exc:
        log_external_access(
            agent=agent_id,
            endpoint="doc",
            path=rel,
            result_count=0,
            ok=False,
            client_host=request.client.host if request.client else None,
            error=str(exc),
        )
        raise HTTPException(404, str(exc)) from exc
    except ValueError as exc:
        log_external_access(
            agent=agent_id,
            endpoint="doc",
            path=rel,
            result_count=0,
            ok=False,
            client_host=request.client.host if request.client else None,
            error=str(exc),
        )
        raise HTTPException(400, str(exc)) from exc
    log_external_access(
        agent=agent_id,
        endpoint="doc",
        path=rel,
        result_count=1,
        ok=True,
        client_host=request.client.host if request.client else None,
    )
    return doc


@app.get("/api/external/access-log")
def api_external_access_log(
    limit: int = 50,
    agent: str | None = None,
) -> dict[str, Any]:
    """Recent vault API calls from external agents (intake gateway, panel, …)."""
    entries = read_external_access_log(limit=min(max(limit, 1), 200), agent=agent)
    intake = intake_access_summary(within_minutes=60)
    return {
        "entries": entries,
        "intake": intake,
        "total": len(entries),
    }


@app.post("/api/vault/open-obsidian")
def api_vault_open_obsidian() -> dict[str, Any]:
    try:
        return open_obsidian_vault()
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(500, f"Could not open Obsidian: {exc}") from exc


@app.get("/api/graphify/status")
def api_graphify_status() -> dict[str, Any]:
    from src.integrations.graphify_jobs import get_graphify_job

    stats = get_graph_stats()
    cache = read_cache("graphify_status.json") or {}
    return {**cache, **stats, "job": get_graphify_job()}


@app.get("/api/agents")
def api_agents() -> dict[str, Any]:
    return get_agents_status()


@app.get("/api/token-usage")
def api_token_usage() -> dict[str, Any]:
    return get_usage_summary()


@app.post("/api/sync")
def api_sync() -> dict[str, Any]:
    return sync_all(run_graphify=True)


@app.post("/api/graphify/update")
def api_graphify_update() -> dict[str, Any]:
    try:
        return graphify_update()
    except GraphifyError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/vault/convert/plan")
def api_vault_convert_plan(body: VaultConvertPlanRequest) -> dict[str, Any]:
    return run_convert_pipeline(body.raw, answers=body.answers or {})


@app.post("/api/vault/convert/translate")
def api_vault_convert_translate(body: VaultConvertTranslateRequest) -> dict[str, Any]:
    try:
        return translate_document(body.raw)
    except LMStudioError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/api/vault/convert/transcribe")
async def api_vault_convert_transcribe(file: UploadFile = File(...)) -> dict[str, Any]:
    if not transcribe_is_available():
        raise HTTPException(
            503,
            "Farsi STT not installed — run ./run.sh transcribe-install",
        )

    name = (file.filename or "audio").strip()
    suffix = Path(name).suffix.lower()
    if suffix and suffix not in ALLOWED_AUDIO_SUFFIXES:
        allowed = ", ".join(sorted(ALLOWED_AUDIO_SUFFIXES))
        raise HTTPException(400, f"Unsupported audio type {suffix!r} — use {allowed}")

    import tempfile

    tmp_suffix = suffix or ".wav"
    try:
        with tempfile.NamedTemporaryFile(suffix=tmp_suffix, delete=False) as tmp:
            tmp_path = Path(tmp.name)
            while chunk := await file.read(1024 * 1024):
                tmp.write(chunk)
        result = await asyncio.to_thread(transcribe_fa, tmp_path, source_name=name)
    except TranscribeError as exc:
        raise HTTPException(400, str(exc)) from exc
    finally:
        if "tmp_path" in locals() and tmp_path.is_file():
            tmp_path.unlink(missing_ok=True)

    return result


@app.get("/api/vault/daily/today")
def api_vault_daily_today() -> dict[str, Any]:
    out = daily_status()
    out["week"] = scan_week_journals(anchor=out.get("date"))
    return out


@app.post("/api/vault/daily/highlights")
def api_vault_daily_highlights(body: DailyHighlightsRequest) -> dict[str, Any]:
    try:
        return update_daily_highlights(
            date=body.date.strip() or None,
            use_llm=body.use_llm,
            replace=body.replace,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(500, f"Could not update highlights: {exc}") from exc


@app.get("/api/vault/weekly/status")
def api_vault_weekly_status(*, anchor: str = "") -> dict[str, Any]:
    return scan_week_journals(anchor=anchor.strip() or None)


@app.post("/api/vault/weekly/compile")
def api_vault_weekly_compile(body: WeeklyCompileRequest) -> dict[str, Any]:
    try:
        return compile_weekly_digest(
            anchor=body.anchor.strip() or None,
            auto_extract_highlights=body.auto_extract_highlights,
            append=body.append,
            refresh=body.refresh,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(500, f"Could not compile weekly: {exc}") from exc


@app.get("/api/meet/calendar")
def api_meet_calendar(*, days: int = 7, limit: int = 20) -> dict[str, Any]:
    try:
        from datetime import datetime, timedelta, timezone

        now = datetime.now(timezone.utc)
        events = list_meet_events(
            time_min=now - timedelta(hours=6),
            time_max=now + timedelta(days=max(1, min(days, 30))),
            limit=max(1, min(limit, 50)),
        )
        return {"events": events, "count": len(events)}
    except GoogleMeetError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.get("/api/meet/status")
def api_meet_status() -> dict[str, Any]:
    st = meet_status()
    st["last_poll"] = read_cache("meet_poll_last.json")
    st["auto_poll"] = get_settings().clio_meet_auto_poll
    st["poll_interval_sec"] = get_settings().clio_meet_poll_interval_sec
    return st


@app.post("/api/meet/poll")
def api_meet_poll(body: MeetPollRequest) -> dict[str, Any]:
    try:
        return poll_and_ingest(limit=body.limit, also_daily=body.also_daily)
    except GoogleMeetError as exc:
        raise HTTPException(503, str(exc)) from exc


@app.post("/api/meet/drive/ingest")
def api_meet_drive_ingest(body: MeetDriveIngestRequest) -> dict[str, Any]:
    fid = body.file_id.strip()
    if not fid:
        raise HTTPException(400, "Missing file_id")
    try:
        return ingest_drive_recording(fid, also_daily=body.also_daily)
    except GoogleMeetError as exc:
        raise HTTPException(503, str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/meet/upload")
async def api_meet_upload(
    file: UploadFile = File(...),
    *,
    also_daily: bool = True,
) -> dict[str, Any]:
    if not transcribe_is_available():
        raise HTTPException(
            503,
            "Farsi STT not installed — run ./run.sh transcribe-install",
        )

    name = (file.filename or "meet-recording").strip()
    suffix = Path(name).suffix.lower()
    if suffix and suffix not in ALLOWED_MEET_SUFFIXES:
        allowed = ", ".join(sorted(ALLOWED_MEET_SUFFIXES))
        raise HTTPException(400, f"Unsupported file type {suffix!r} — use {allowed}")

    import tempfile

    tmp_suffix = suffix or ".mp4"
    try:
        with tempfile.NamedTemporaryFile(suffix=tmp_suffix, delete=False) as tmp:
            tmp_path = Path(tmp.name)
            while chunk := await file.read(1024 * 1024):
                tmp.write(chunk)
        result = await asyncio.to_thread(
            ingest_meet_recording,
            tmp_path,
            source_id=f"upload:{name}",
            also_daily=also_daily,
        )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    finally:
        if "tmp_path" in locals() and tmp_path.is_file():
            tmp_path.unlink(missing_ok=True)

    return result


@app.post("/api/vault/write")
def api_vault_write(body: VaultWriteRequest) -> dict[str, Any]:
    title = body.title.strip()
    note_body = body.body.strip()
    if not title:
        raise HTTPException(400, "Title required")
    if not note_body:
        raise HTTPException(400, "Body required")
    template = (body.template.strip() or "mirror").lower()
    try:
        if template == "daily_journal":
            result = write_daily_journal(
                body=note_body,
                append=body.append,
                from_convert=body.from_convert,
                translated=body.translated,
                auto_highlights=body.auto_highlights,
                highlights_use_llm=body.highlights_use_llm,
                auto_weekly=body.auto_weekly,
            )
        else:
            result = write_vault_native(
                title=title,
                body=note_body,
                team=body.team.strip() or "General",
                topic=body.topic.strip() or "root",
                template=template,
                from_convert=body.from_convert,
                translated=body.translated,
            )
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(500, f"Could not write vault note: {exc}") from exc
    return result


@app.post("/api/graphify/query")
def api_graphify_query(body: GraphQueryRequest) -> dict[str, Any]:
    q = body.question.strip()
    if not q:
        raise HTTPException(400, "Empty question")
    try:
        fast, session_id = handle_query_message(
            q,
            budget=body.budget,
            session_id=body.session_id,
            synthesize=body.synthesize,
        )
        out = dict(fast.query_result or {})
        out["session_id"] = session_id
        out["synthesized"] = fast.synthesized
        if fast.usage:
            out["usage"] = fast.usage
        if fast.synthesized:
            out["answer_text"] = fast.reply
        return out
    except GraphifyError as exc:
        raise HTTPException(400, str(exc)) from exc
    except OSError as exc:
        raise HTTPException(500, f"Graphify query failed: {exc}") from exc


@app.get("/api/kanban")
def api_kanban_list(*, status: str | None = None, mine: bool = False) -> dict[str, Any]:
    try:
        if status or mine:
            return {"tasks": list_tasks(status=status, mine=mine)}
        return board_stats()
    except KanbanError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/kanban/{task_id}/complete")
def api_kanban_complete(task_id: str) -> dict[str, Any]:
    if not task_id.startswith("t_"):
        raise HTTPException(400, "Invalid task id")
    try:
        result = complete_tasks(task_id)
        append_audit("kanban_complete", task_id=task_id)
        return result
    except KanbanError as exc:
        raise HTTPException(400, str(exc)) from exc


def _safe_kanban_stats() -> dict[str, Any]:
    try:
        return board_stats()
    except KanbanError as exc:
        team = sorted(get_team_assignees())
        labels = get_assignee_labels()
        return {
            "total": 0,
            "tasks": [],
            "by_status": {},
            "profile": "clio",
            "board": "clio",
            "team_assignees": team,
            "assignee_labels": {k: labels.get(k, k) for k in team},
            "error": str(exc),
        }


@app.get("/api/bootstrap")
def api_bootstrap() -> dict[str, Any]:
    graph_stats = get_graph_stats()
    cache = read_cache("graphify_status.json") or {}
    graphify = {**cache, **graph_stats}
    return {
        "health": api_health(),
        "overview": api_overview(),
        "repos": api_repos(),
        "graphify": graphify,
        "agents": get_agents_status(graph_stats=graph_stats),
        "tokenUsage": get_usage_summary(),
        "kanban": _safe_kanban_stats(),
        "agentDb": _safe_agent_db(),
        "approvals": api_approvals(),
    }


@app.post("/api/chat", response_model=ChatResponse)
def api_chat(body: ChatRequest) -> ChatResponse:
    message = body.message.strip()
    if not message:
        raise HTTPException(400, "Empty message")

    kanban = try_handle_kanban_chat(message)
    if kanban is not None:
        append_audit("dashboard_chat_kanban", route=kanban.route)
        return ChatResponse(reply=kanban.reply, agent=kanban.agent, route=kanban.route)

    try:
        result = handle_dashboard_chat(
            message,
            history=body.history,
            session_id=body.session_id,
            mode=body.mode,
        )
    except Exception as exc:
        append_audit("dashboard_chat_error", error=str(exc)[:300])
        raise HTTPException(500, f"Chat failed: {exc}") from exc
    event = "dashboard_chat_fast" if result.route not in {"hermes", "local"} else "dashboard_chat_local"
    if result.route == "hermes":
        event = "dashboard_chat_hermes"
    append_audit(event, route=result.route, agent=result.agent, synthesized=result.synthesized)
    return ChatResponse(
        reply=result.reply,
        agent=result.agent,
        route=result.route,
        query_result=result.query_result,
        session_id=result.session_id,
        synthesized=result.synthesized,
        usage=result.usage,
        wireframe_assets=result.wireframe_assets,
    )


@app.get("/api/wireframes/{bundle_id}/{filename}")
def api_wireframe_png(bundle_id: str, filename: str) -> FileResponse:
    from src.integrations.feature_wireframes import resolve_wireframe_file

    path = resolve_wireframe_file(bundle_id, filename)
    if path is None:
        raise HTTPException(404, "Wireframe not found")
    return FileResponse(path, media_type="image/png")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def main() -> None:
    import uvicorn

    port = get_settings().clio_dashboard_port
    uvicorn.run("src.dashboard.app:app", host="127.0.0.1", port=port, reload=False)


if __name__ == "__main__":
    main()
