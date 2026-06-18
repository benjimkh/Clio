"""Delegate dashboard chat to Hermes profile `clio`."""

from __future__ import annotations

from forge_hermes_bridge import HermesChatError, HermesChatResult, run_hermes_chat as _run
from forge_hermes_bridge import run_hermes_remember as _remember

from src.integrations.hermes_usage import attach_hermes_usage, snapshot_session_tokens

PROFILE_SLUG = "clio"


def run_hermes_chat(
    message: str,
    *,
    timeout: int = 600,
    resume_session_id: str | None = None,
    source: str = "dashboard",
    usage_agent: str | None = None,
    usage_route: str | None = None,
) -> HermesChatResult:
    before_tokens = snapshot_session_tokens(resume_session_id)
    result = _run(
        PROFILE_SLUG,
        message,
        cli_env_var="CLIO_HERMES_CLI",
        timeout=timeout,
        resume_session_id=resume_session_id,
        source=source,
    )
    return attach_hermes_usage(
        result,
        before_tokens=before_tokens,
        agent=usage_agent,
        route=usage_route,
    )


def run_hermes_remember(fact: str, *, timeout: int = 120) -> HermesChatResult:
    before_tokens = snapshot_session_tokens(None)
    result = _remember(
        PROFILE_SLUG,
        fact,
        cli_env_var="CLIO_HERMES_CLI",
        timeout=timeout,
    )
    return attach_hermes_usage(
        result,
        before_tokens=before_tokens,
        agent="memory",
        route="remember",
    )


__all__ = [
    "HermesChatError",
    "HermesChatResult",
    "PROFILE_SLUG",
    "run_hermes_chat",
    "run_hermes_remember",
]
