"""Hermes CLI bridge for Forge agent dashboards."""

from forge_hermes_bridge.cli import HermesCliError, resolve_hermes_bin
from forge_hermes_bridge.chat import (
    HermesChatError,
    HermesChatResult,
    append_profile_memory,
    hermes_profile_ready,
    parse_hermes_chat_output,
    run_hermes_chat,
    run_hermes_remember,
)
from forge_hermes_bridge.routing import resolve_chat_route

__all__ = [
    "HermesCliError",
    "HermesChatError",
    "HermesChatResult",
    "append_profile_memory",
    "hermes_profile_ready",
    "resolve_hermes_bin",
    "parse_hermes_chat_output",
    "resolve_chat_route",
    "run_hermes_chat",
    "run_hermes_remember",
]
