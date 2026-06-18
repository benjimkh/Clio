"""Smart dashboard chat routing — local pipeline vs Hermes CLI."""

from __future__ import annotations

from collections.abc import Callable

from forge_hermes_bridge.chat import hermes_profile_ready

PreferLocal = Callable[[str], bool]


def resolve_chat_route(
    message: str,
    *,
    profile_slug: str,
    backend_setting: str = "hermes",
    prefer_local: PreferLocal,
) -> str:
    """Return ``local`` or ``hermes`` for POST /api/chat."""
    if (backend_setting or "hermes").lower() == "local":
        return "local"
    if not hermes_profile_ready(profile_slug):
        return "local"
    text = (message or "").strip()
    if not text:
        return "local"
    if prefer_local(text):
        return "local"
    return "hermes"
