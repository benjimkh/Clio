"""Greeter — thin wrapper over forge_greeter (enable when chat pipeline wired)."""

from __future__ import annotations

from forge_greeter import GreeterResult, run_greeter as _run_greeter

from src.integrations.greeter_runtime import build_greeter_runtime

__all__ = ["GreeterResult", "run_greeter"]


def run_greeter(message: str, *, history: list[dict[str, str]] | None = None) -> GreeterResult:
    return _run_greeter(message, build_greeter_runtime(), history=history)
