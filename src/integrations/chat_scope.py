"""Scope gate — delegates to forge_greeter (clio profile)."""

from __future__ import annotations

from forge_greeter import evaluate_chat_scope as _evaluate

from src.integrations.greeter_runtime import (
    get_greeting_reply,
    get_help_reply,
    get_refusal,
    get_scope_config,
)

REFUSAL = get_refusal()
GREETING_REPLY = get_greeting_reply()
HELP_REPLY = get_help_reply()


def evaluate_chat_scope(message: str) -> tuple[str | None, str]:
    return _evaluate(message, get_scope_config())
