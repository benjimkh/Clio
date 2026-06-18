"""Resolve graphify CLI binary."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path


class GraphifyCliError(Exception):
    pass


def resolve_graphify_bin(*, project_root: Path | None = None, venv_python: str | None = None) -> str:
    """Return path to graphify executable."""
    candidates: list[str] = []
    if project_root is not None:
        candidates.append(str(project_root / ".venv" / "bin" / "graphify"))
    if venv_python:
        candidates.append(str(Path(venv_python).resolve().parent / "graphify"))
    which = shutil.which("graphify")
    if which:
        candidates.append(which)
    candidates.append(str(Path(sys.executable).resolve().parent / "graphify"))

    for path in candidates:
        if path and Path(path).is_file():
            return path
    raise GraphifyCliError(
        "graphify CLI not installed — pip install graphifyy (see docs/GRAPHIFY.md)"
    )
