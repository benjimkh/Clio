"""Shared chat fast-path result."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class FastChatResult:
    reply: str
    agent: str = "clio"
    route: str = "local"
    query_result: dict[str, Any] | None = field(default=None)
    session_id: str | None = None
    synthesized: bool = False
    usage: dict[str, Any] | None = None
    wireframe_assets: list[dict[str, str]] | None = None
