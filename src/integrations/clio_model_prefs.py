"""Read Clio Hermes profile pin — panel Settings drives synth backend."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import yaml

_HERMES_HOME = Path(os.environ.get("HERMES_HOME", str(Path.home() / ".hermes")))
_PROFILES_DIR = Path(os.environ.get("HERMES_PROFILES_DIR") or (_HERMES_HOME / "profiles"))
_RUNTIME_PIN = Path(__file__).resolve().parent.parent.parent / "data" / "runtime" / "model_pin.json"

# API providers → always Hermes (profile config), never local LM Studio Qwen.
_API_PROVIDERS = frozenset({
    "deepseek",
    "anthropic",
    "openai",
    "google",
    "openrouter",
    "groq",
    "mistral",
    "xai",
})


def _read_yaml_pin(profile: str = "clio") -> dict[str, str]:
    path = _PROFILES_DIR / profile / "config.yaml"
    if not path.is_file():
        return {}
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError:
        return {}
    if not isinstance(data, dict):
        return {}
    m = data.get("model") or {}
    return {
        "provider": str(m.get("provider") or "").strip().lower(),
        "model": str(m.get("default") or m.get("model") or "").strip(),
    }


def _read_runtime_pin() -> dict[str, str]:
    if not _RUNTIME_PIN.is_file():
        return {}
    try:
        data = json.loads(_RUNTIME_PIN.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}
    if not isinstance(data, dict):
        return {}
    return {
        "provider": str(data.get("provider") or "").strip().lower(),
        "model": str(data.get("model") or "").strip(),
    }


def get_clio_model_pin() -> dict[str, str]:
    """Merged pin: runtime file (panel POST) overrides config.yaml."""
    pin = _read_yaml_pin("clio")
    pin.update({k: v for k, v in _read_runtime_pin().items() if v})
    return pin


def write_runtime_pin(*, provider: str, model: str) -> dict[str, str]:
    _RUNTIME_PIN.parent.mkdir(parents=True, exist_ok=True)
    payload = {"provider": provider.strip().lower(), "model": model.strip()}
    _RUNTIME_PIN.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def prefer_hermes_synth() -> bool:
    """True when panel pinned an API provider — skip local Qwen LM Studio."""
    provider = get_clio_model_pin().get("provider") or ""
    if provider in _API_PROVIDERS:
        return True
    if provider == "codex":
        return True
    return False


def synth_backend_hint() -> str | None:
    """Override for resolve_synthesize_backend when API provider pinned."""
    if prefer_hermes_synth():
        return "hermes"
    return None


def model_pin_status() -> dict[str, Any]:
    pin = get_clio_model_pin()
    return {
        "profile": "clio",
        "provider": pin.get("provider") or "",
        "model": pin.get("model") or "",
        "prefer_hermes": prefer_hermes_synth(),
        "config_path": str(_PROFILES_DIR / "clio" / "config.yaml"),
        "runtime_pin_path": str(_RUNTIME_PIN),
    }
