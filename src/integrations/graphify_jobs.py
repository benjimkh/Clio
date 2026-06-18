"""Async graphify rebuild after vault writes — tier-1 background job."""

from __future__ import annotations

import threading
from datetime import datetime, timezone
from typing import Any

from src.config import get_settings
from src.integrations.cache_store import append_audit, read_cache, utc_now, write_cache
from src.integrations.graphify_bridge import GraphifyError, graphify_update
from src.integrations.kanban_ops import note_sync_kanban

_JOB_CACHE = "graphify_job.json"
_STALE_RUNNING_SEC = 120
_lock = threading.Lock()
_worker_started = False


def _parse_ts(value: str) -> datetime | None:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def _job_is_stale(job: dict[str, Any]) -> bool:
    if job.get("status") not in {"running", "queued"}:
        return False
    if _worker_started:
        return False
    ts = _parse_ts(str(job.get("updated_at") or job.get("started_at") or ""))
    if not ts:
        return True
    age = (datetime.now(timezone.utc) - ts).total_seconds()
    return age > _STALE_RUNNING_SEC


def get_graphify_job() -> dict[str, Any]:
    job = read_cache(_JOB_CACHE) or {}
    if not job:
        return {"status": "idle"}
    if _job_is_stale(job):
        job = {
            **job,
            "status": "stale",
            "error": "Graphify job interrupted (no active worker)",
            "finished_at": utc_now(),
        }
        _set_job(job)
    return job


def _set_job(payload: dict[str, Any]) -> None:
    payload["updated_at"] = utc_now()
    write_cache(_JOB_CACHE, payload)


def _run_graphify_job() -> None:
    global _worker_started
    try:
        while True:
            try:
                result = graphify_update()
                _set_job(
                    {
                        "status": "ok",
                        "finished_at": utc_now(),
                        "graphify_status": result.get("status", "ok"),
                    }
                )
                note_sync_kanban({"graphify": result, "errors": []})
                append_audit("graphify_job_ok", status=result.get("status", "ok"))
            except GraphifyError as exc:
                err = str(exc)[:2000]
                _set_job({"status": "failed", "finished_at": utc_now(), "error": err})
                note_sync_kanban({"graphify": None, "graphify_error": err, "errors": []})
                append_audit("graphify_job_failed", error=err)
                break

            with _lock:
                job = read_cache(_JOB_CACHE) or {}
                if job.pop("coalesce_pending", False):
                    job["status"] = "running"
                    _set_job(job)
                    continue
                break
    finally:
        with _lock:
            _worker_started = False


def enqueue_graphify_rebuild(*, source: str, trigger_path: str = "") -> dict[str, Any]:
    """Queue or run a corpus rebuild (doc sync, vault write, manual)."""
    settings = get_settings()
    audit_event = "graphify_rebuild" if source == "doc_sync" else "graphify_after_vault_write"
    if not settings.clio_graphify_async_after_write:
        try:
            result = graphify_update()
            note_sync_kanban({"graphify": result, "errors": []})
            append_audit(
                audit_event,
                vault_path=trigger_path or None,
                source=source,
                status=result.get("status", "ok"),
                mode="sync",
            )
            return {**result, "graphify_mode": "sync"}
        except GraphifyError as exc:
            err = str(exc)
            note_sync_kanban({"graphify": None, "graphify_error": err, "errors": []})
            append_audit(
                audit_event,
                vault_path=trigger_path or None,
                source=source,
                status="failed",
                error=err[:500],
                mode="sync",
            )
            return {"status": "failed", "graphify_error": err, "graphify_mode": "sync"}

    global _worker_started
    should_start = False
    with _lock:
        job = read_cache(_JOB_CACHE) or {}
        if _job_is_stale(job):
            job.pop("error", None)
            job["status"] = "idle"
        paths = list(job.get("trigger_paths") or [])
        if trigger_path and trigger_path not in paths:
            paths.append(trigger_path)
        if _worker_started:
            job.update(
                {
                    "coalesce_pending": True,
                    "trigger_paths": paths[-12:],
                    "source": source,
                }
            )
            _set_job(job)
        else:
            job.update(
                {
                    "status": "running",
                    "queued_at": utc_now(),
                    "started_at": utc_now(),
                    "trigger_paths": paths[-12:],
                    "source": source,
                    "coalesce_pending": False,
                }
            )
            _set_job(job)
            _worker_started = True
            should_start = True

    append_audit(
        audit_event,
        vault_path=trigger_path or None,
        source=source,
        status="queued" if should_start or _worker_started else "coalesced",
        mode="async",
    )

    if should_start:
        threading.Thread(target=_run_graphify_job, name="clio-graphify-job", daemon=True).start()

    return {"status": "queued", "graphify_mode": "async", "job": get_graphify_job()}


def enqueue_graphify_after_write(*, vault_path: str, source: str) -> dict[str, Any]:
    """Queue a corpus rebuild after a vault write; coalesce bursts while pending/running."""
    out = enqueue_graphify_rebuild(source=source, trigger_path=vault_path)
    if out.get("graphify_mode") == "sync":
        if out.get("status") == "failed":
            return {
                "graphify": "failed",
                "graphify_error": out.get("graphify_error"),
                "graphify_mode": "sync",
            }
        return {"graphify": out.get("status", "ok"), "graphify_mode": "sync"}
    return {"graphify": "queued", "graphify_mode": "async", "job": out.get("job")}
