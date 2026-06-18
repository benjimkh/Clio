"""Load project greeter profile YAML — supports file: references."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from forge_greeter.scope import ScopeConfig

_FILE_PREFIX = "file:"


def load_profile(path: Path) -> dict[str, Any]:
    if not path.is_file():
        raise FileNotFoundError(f"Greeter profile not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Invalid greeter profile: {path}")
    return data


def _resolve_text(value: str, base_dir: Path) -> str:
    raw = value.strip()
    if raw.startswith(_FILE_PREFIX):
        rel = raw[len(_FILE_PREFIX) :].strip()
        path = (base_dir / rel).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Greeter profile file missing: {path}")
        return path.read_text(encoding="utf-8").strip()
    return raw


def _scope_field(scope: dict[str, Any], key: str, base_dir: Path) -> str:
    value = scope.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Greeter profile scope missing {key}")
    return _resolve_text(value, base_dir)


def scope_from_profile(data: dict[str, Any], *, base_dir: Path | None = None) -> ScopeConfig:
    scope = data.get("scope")
    if not isinstance(scope, dict):
        raise ValueError("Greeter profile missing scope section")
    root = base_dir or Path(".")
    return ScopeConfig.from_dict(
        {
            "in_scope": _scope_field(scope, "in_scope", root),
            "out_of_scope": _scope_field(scope, "out_of_scope", root),
            "refusal": _scope_field(scope, "refusal", root),
            "greeting_reply": _scope_field(scope, "greeting_reply", root),
            "help_reply": _scope_field(scope, "help_reply", root),
        }
    )


def system_prompt_from_profile(data: dict[str, Any], *, base_dir: Path | None = None) -> str:
    prompt = data.get("system_prompt")
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("Greeter profile missing system_prompt")
    root = base_dir or Path(".")
    return _resolve_text(prompt, root)
