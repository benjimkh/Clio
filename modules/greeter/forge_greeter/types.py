"""Shared greeter types."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class GreeterResult:
    reply: str | None
    handoff: bool
    intent: str
    summary: str
    agent: str = "greeter"
    used_llm: bool = False
