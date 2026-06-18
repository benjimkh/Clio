"""Resolve Hermes CLI binary — avoids profile alias wrappers that need PATH."""

from __future__ import annotations

import os
import shutil
from pathlib import Path


class HermesCliError(Exception):
    pass


def resolve_hermes_bin() -> str:
    """Return absolute path to ``hermes`` (not the per-profile ``athena`` alias)."""
    explicit = os.environ.get("HERMES_BIN", "").strip()
    if explicit and Path(explicit).is_file():
        return explicit

    local = Path.home() / ".local" / "bin" / "hermes"
    if local.is_file():
        return str(local)

    venv = Path.home() / ".hermes" / "hermes-agent" / "venv" / "bin" / "hermes"
    if venv.is_file():
        return str(venv)

    found = shutil.which("hermes")
    if found:
        return found

    raise HermesCliError(
        "hermes CLI not found — install Hermes Agent or set HERMES_BIN"
    )
