"""Wire Clio to forge_greeter module."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from forge_greeter import (
    GreeterRuntime,
    load_profile,
    scope_from_profile,
    system_prompt_from_profile,
)
from forge_greeter.scope import ScopeConfig

from src.config import PROJECT_ROOT, get_settings

MODULE_ROOT = PROJECT_ROOT.parent / "Forge" / "modules" / "greeter"
PROFILE = MODULE_ROOT / "profiles" / "clio" / "profile.yaml"
PROFILE_DIR = PROFILE.parent


@lru_cache
def _data() -> dict:
    return load_profile(PROFILE)


@lru_cache
def get_scope_config() -> ScopeConfig:
    return scope_from_profile(_data(), base_dir=PROFILE_DIR)


def get_refusal() -> str:
    return get_scope_config().refusal


def get_greeting_reply() -> str:
    return get_scope_config().greeting_reply


def get_help_reply() -> str:
    return get_scope_config().help_reply


def _intent_from_text(text: str) -> str:
    lower = (text or "").strip().lower()
    if lower in {"help", "?"}:
        return "help"
    if lower in {"sync", "sync docs", "sync-docs"}:
        return "sync"
    if lower in {"status", "sync status"}:
        return "status"
    if lower.startswith("graph:") or "graphify" in lower:
        return "graphify"
    if lower.startswith("vault:") or "convert" in lower:
        return "vault"
    if lower.startswith("kanban"):
        return "kanban"
    if lower.startswith("remember:"):
        return "remember"
    return "general"


def build_greeter_runtime() -> GreeterRuntime:
    data = _data()
    settings = get_settings()
    return GreeterRuntime(
        scope=scope_from_profile(data, base_dir=PROFILE_DIR),
        system_prompt=system_prompt_from_profile(data, base_dir=PROFILE_DIR),
        intent_from_text=_intent_from_text,
        run_lmstudio=lambda *a, **k: "",
        append_audit=lambda *a, **k: None,
        model=getattr(settings, "lmstudio_model_9b", "qwen2.5-9b-instruct"),
        lmstudio_error_type=Exception,
    )
