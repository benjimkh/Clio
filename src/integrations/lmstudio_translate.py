"""Load PersianMind / TranslateGemma in LM Studio — same stack as Iris fleet translation."""

from __future__ import annotations

import subprocess
import threading
import time
from dataclasses import dataclass
from typing import Any, Literal

import httpx

from src.config import PROJECT_ROOT, get_settings
from src.integrations.translate_locale import Locale

TranslateBackend = Literal["persianmind", "translategemma"]

_START_LOCK = threading.Lock()
_LAST_ATTEMPT = 0.0
_MIN_RETRY_S = 45.0
_IN_PROGRESS = False
_LOADED_BACKEND: TranslateBackend | None = None


@dataclass(frozen=True)
class TranslateModelSpec:
    backend: TranslateBackend
    model_key: str
    model_id: str
    source_tag: str


def _port_from_base_url(base_url: str) -> int:
    host = base_url.rstrip("/").removesuffix("/v1")
    return int(host.rsplit(":", 1)[-1])


def _model_loaded(base_url: str, model_id: str) -> bool:
    try:
        with httpx.Client(timeout=2.0) as client:
            resp = client.get(f"{base_url.rstrip('/')}/models")
        if resp.status_code != 200:
            return False
        ids = [str(m.get("id") or "") for m in resp.json().get("data") or []]
        return model_id in ids
    except (httpx.HTTPError, ValueError, TypeError):
        return False


def _spec_for(backend: TranslateBackend) -> TranslateModelSpec:
    settings = get_settings()
    if backend == "persianmind":
        return TranslateModelSpec(
            backend="persianmind",
            model_key=settings.iris_translate_persianmind_key,
            model_id=settings.iris_translate_persianmind_id,
            source_tag="llm_persianmind",
        )
    return TranslateModelSpec(
        backend="translategemma",
        model_key=settings.iris_translate_translategemma_key,
        model_id=settings.iris_translate_translategemma_id,
        source_tag="llm_translategemma",
    )


def translate_models_for_locale(locale: Locale) -> list[TranslateModelSpec]:
    """Persian → PersianMind first; Arabic/other → TranslateGemma first (Iris rules)."""
    if locale == "fa":
        order: list[TranslateBackend] = ["persianmind", "translategemma"]
    else:
        order = ["translategemma", "persianmind"]
    return [_spec_for(name) for name in order]


def ensure_translate_model(
    *,
    backend: TranslateBackend,
    force: bool = False,
) -> dict[str, Any]:
    """Unload other LLMs and load the requested translation model only."""
    global _LAST_ATTEMPT, _IN_PROGRESS, _LOADED_BACKEND

    settings = get_settings()
    if not settings.iris_translate_enabled and not force:
        return {"ok": False, "autostart": False, "detail": "translate disabled"}

    spec = _spec_for(backend)
    base = settings.lmstudio_base_url

    if _model_loaded(base, spec.model_id):
        _LOADED_BACKEND = backend
        return {"ok": True, "autostart": False, "detail": f"{spec.model_id} ready", "backend": backend}

    if not settings.lmstudio_auto_start and not force:
        return {"ok": False, "autostart": False, "detail": "autostart disabled"}

    now = time.monotonic()
    with _START_LOCK:
        if _IN_PROGRESS:
            return {"ok": False, "autostart": True, "detail": "start in progress"}
        if not force and now - _LAST_ATTEMPT < _MIN_RETRY_S:
            return {"ok": False, "autostart": False, "detail": "retry cooldown"}
        _LAST_ATTEMPT = now
        _IN_PROGRESS = True

    script = PROJECT_ROOT / "scripts" / "start_lmstudio_translate.sh"
    detail = "starting"
    ok = False
    try:
        if not script.is_file():
            return {"ok": False, "autostart": True, "detail": f"missing {script}"}

        env = {
            **__import__("os").environ,
            "LMSTUDIO_CLI": settings.lmstudio_cli,
            "LMSTUDIO_PORT": str(_port_from_base_url(base)),
            "LMSTUDIO_TRANSLATE_MODEL_KEY": spec.model_key,
            "LMSTUDIO_TRANSLATE_MODEL_ID": spec.model_id,
            "LMSTUDIO_TRANSLATE_CONTEXT_LENGTH": str(settings.iris_translate_context_length),
            "IRIS_TRANSLATE_UNLOAD_OTHERS": "true" if settings.iris_translate_unload_others else "false",
        }
        proc = subprocess.run(
            ["/bin/bash", str(script)],
            cwd=str(PROJECT_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=240,
        )
        ok = proc.returncode == 0 and _model_loaded(base, spec.model_id)
        tail = (proc.stdout or proc.stderr or "").strip().splitlines()
        detail = tail[-1] if tail else ("ready" if ok else f"exit {proc.returncode}")
        if ok:
            _LOADED_BACKEND = backend
    except subprocess.TimeoutExpired:
        detail = "start timed out (240s)"
    except OSError as exc:
        detail = str(exc)
    finally:
        with _START_LOCK:
            _IN_PROGRESS = False

    return {"ok": ok, "autostart": True, "detail": detail, "backend": backend}
