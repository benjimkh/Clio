"""Ensure Clio synth model is loaded in LM Studio — unloads other LLMs when switching."""

from __future__ import annotations

import subprocess
import threading
import time
from typing import Any

import httpx

from src.config import PROJECT_ROOT, get_settings

_START_LOCK = threading.Lock()
_LAST_ATTEMPT = 0.0
_MIN_RETRY_S = 45.0
_IN_PROGRESS = False

_14B_START_LOCK = threading.Lock()
_14B_LAST_ATTEMPT = 0.0
_14B_IN_PROGRESS = False


def _port_from_base_url(base_url: str) -> int:
    host = base_url.rstrip("/").removesuffix("/v1")
    return int(host.rsplit(":", 1)[-1])


def synth_model_loaded(*, model_id: str | None = None) -> bool:
    settings = get_settings()
    target = model_id or settings.lmstudio_model_9b
    base = settings.lmstudio_base_url
    try:
        with httpx.Client(timeout=2.0) as client:
            resp = client.get(f"{base.rstrip('/')}/models")
        if resp.status_code != 200:
            return False
        ids = [str(m.get("id") or "") for m in resp.json().get("data") or []]
        return target in ids
    except (httpx.HTTPError, ValueError, TypeError):
        return False


def ensure_clio_synth_model(*, force: bool = False) -> dict[str, Any]:
    """Load Clio synth model via tier-1 shell script (Forge agent slot defaults)."""
    global _LAST_ATTEMPT, _IN_PROGRESS

    settings = get_settings()
    if not settings.clio_synth_auto_load and not force:
        return {"ok": False, "autostart": False, "detail": "clio synth autoload disabled"}

    model_id = settings.lmstudio_model_9b
    if synth_model_loaded(model_id=model_id):
        return {"ok": True, "autostart": False, "detail": f"{model_id} ready", "model_id": model_id}

    if not settings.lmstudio_auto_start and not force:
        return {"ok": False, "autostart": False, "detail": "LMSTUDIO_AUTO_START disabled"}

    now = time.monotonic()
    with _START_LOCK:
        if _IN_PROGRESS:
            return {"ok": False, "autostart": True, "detail": "start in progress"}
        if not force and now - _LAST_ATTEMPT < _MIN_RETRY_S:
            return {"ok": False, "autostart": False, "detail": "retry cooldown"}
        _LAST_ATTEMPT = now
        _IN_PROGRESS = True

    script = PROJECT_ROOT / "scripts" / "start_lmstudio_clio.sh"
    detail = "starting"
    ok = False
    try:
        if not script.is_file():
            return {"ok": False, "autostart": True, "detail": f"missing {script}"}

        env = {
            **__import__("os").environ,
            "LMSTUDIO_CLI": settings.lmstudio_cli,
            "LMSTUDIO_PORT": str(_port_from_base_url(settings.lmstudio_base_url)),
            "CLIO_SYNTH_MODEL_KEY": settings.clio_synth_model_key,
            "CLIO_SYNTH_MODEL_ID": settings.lmstudio_model_9b,
            "CLIO_SYNTH_CONTEXT_LENGTH": str(settings.clio_synth_context_length),
            "CLIO_SYNTH_UNLOAD_OTHERS": "true" if settings.clio_synth_unload_others else "false",
        }
        proc = subprocess.run(
            ["/bin/bash", str(script)],
            cwd=str(PROJECT_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=240,
        )
        ok = proc.returncode == 0 and synth_model_loaded(model_id=model_id)
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()
        detail = tail[-1] if tail else ("ready" if ok else f"exit {proc.returncode}")
    except subprocess.TimeoutExpired:
        detail = "start timed out (240s)"
    except OSError as exc:
        detail = str(exc)
    finally:
        with _START_LOCK:
            _IN_PROGRESS = False

    return {"ok": ok, "autostart": True, "detail": detail, "model_id": model_id}


def model_14b_loaded(*, model_id: str | None = None) -> bool:
    settings = get_settings()
    target = model_id or settings.clio_backend_analyze_model_id
    return synth_model_loaded(model_id=target)


def ensure_clio_14b_model(*, force: bool = False) -> dict[str, Any]:
    """Load 14B instruct for backend repo analysis (unloads other LLMs when switching)."""
    global _14B_LAST_ATTEMPT, _14B_IN_PROGRESS

    settings = get_settings()
    if not settings.clio_backend_analyze_auto_load and not force:
        return {"ok": False, "autostart": False, "detail": "14b autoload disabled"}

    model_id = settings.clio_backend_analyze_model_id
    if model_14b_loaded(model_id=model_id):
        return {"ok": True, "autostart": False, "detail": f"{model_id} ready", "model_id": model_id}

    if not settings.lmstudio_auto_start and not force:
        return {"ok": False, "autostart": False, "detail": "LMSTUDIO_AUTO_START disabled"}

    now = time.monotonic()
    with _14B_START_LOCK:
        if _14B_IN_PROGRESS:
            return {"ok": False, "autostart": True, "detail": "14b start in progress"}
        if not force and now - _14B_LAST_ATTEMPT < _MIN_RETRY_S:
            return {"ok": False, "autostart": False, "detail": "retry cooldown"}
        _14B_LAST_ATTEMPT = now
        _14B_IN_PROGRESS = True

    script = PROJECT_ROOT / "scripts" / "start_lmstudio_14b.sh"
    detail = "starting"
    ok = False
    try:
        if not script.is_file():
            return {"ok": False, "autostart": True, "detail": f"missing {script}"}

        env = {
            **__import__("os").environ,
            "LMSTUDIO_CLI": settings.lmstudio_cli,
            "LMSTUDIO_PORT": str(_port_from_base_url(settings.lmstudio_base_url)),
            "CLIO_14B_MODEL_KEY": settings.clio_14b_model_key,
            "CLIO_14B_MODEL_ID": settings.clio_backend_analyze_model_id,
            "CLIO_14B_CONTEXT_LENGTH": str(settings.clio_14b_context_length),
            "CLIO_14B_UNLOAD_OTHERS": "true" if settings.clio_backend_analyze_unload_others else "false",
        }
        proc = subprocess.run(
            ["/bin/bash", str(script)],
            cwd=str(PROJECT_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=300,
        )
        ok = proc.returncode == 0 and model_14b_loaded(model_id=model_id)
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()
        detail = tail[-1] if tail else ("ready" if ok else f"exit {proc.returncode}")
    except subprocess.TimeoutExpired:
        detail = "14b start timed out (300s)"
    except OSError as exc:
        detail = str(exc)
    finally:
        with _14B_START_LOCK:
            _14B_IN_PROGRESS = False

    return {"ok": ok, "autostart": True, "detail": detail, "model_id": model_id}
