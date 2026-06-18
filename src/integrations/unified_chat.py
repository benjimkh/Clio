"""Gap 1 — unified dashboard chat: tier-1 fast paths → retrieve-then-synthesize → Hermes."""

from __future__ import annotations

from src.config import get_settings
from src.integrations.cache_store import append_audit
from src.integrations.chat_routing import resolve_dashboard_chat_route
from src.integrations.chat_session import (
    build_session_envelope,
    load_session,
    merge_history,
    record_turn,
    save_session,
)
from src.integrations.chat_types import FastChatResult
from src.integrations.graphify_chat import try_handle_fast_chat
from src.integrations.hermes_chat import HermesChatError, run_hermes_chat


def handle_hermes_turn(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult:
    """Hermes with Clio session envelope — does not re-route sync/graphify."""
    sid, session = load_session(session_id)
    merged = merge_history(session.get("turns"), history)
    envelope = build_session_envelope(session, merged)
    prompt = message.strip()
    if envelope:
        prompt = f"{envelope}\n\n---\n\nCurrent message:\n{message.strip()}"

    hermes_resume = session.get("hermes_session_id")
    hermes = run_hermes_chat(
        prompt,
        resume_session_id=hermes_resume,
        timeout=120,
        source="dashboard",
    )

    if hermes.session_id:
        session["hermes_session_id"] = hermes.session_id
    record_turn(session, user=message, assistant=hermes.reply)
    save_session(sid, session)

    append_audit("dashboard_chat_hermes", backend="hermes", route=hermes.route)
    usage = dict(hermes.usage or {"backend": "hermes", "total_tokens": 0})
    usage.setdefault("backend", "hermes")
    return FastChatResult(
        reply=hermes.reply,
        agent=hermes.agent,
        route=hermes.route,
        session_id=sid,
        usage=usage,
    )


def handle_dashboard_chat(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
    mode: str | None = None,
) -> FastChatResult:
    """
    Single chat brain for /api/chat:
    1. Tier-1 fast paths incl. retrieve-then-synthesize for query intents
    2. Hermes for in-scope general chat (with Clio session context)
    3. Local orchestrator fallback when Hermes unavailable

    mode: ops (default) | consult — dedicated tabs skip prefix routing.
    Ops includes graphify/doc queries (former Query tab). Consult includes feature PRD bake (former Plan tab).
    """
    text = (message or "").strip()
    chat_mode = (mode or "ops").lower().strip()
    if chat_mode in {"consult", "business"}:
        from src.integrations.consult_chat import handle_consult_turn

        return handle_consult_turn(text, history=history, session_id=session_id, force=True)

    fast = try_handle_fast_chat(text, history=history, session_id=session_id)
    if fast is not None:
        return fast

    settings = get_settings()
    backend = resolve_dashboard_chat_route(text, backend_setting=settings.clio_chat_backend)
    if backend == "hermes":
        try:
            return handle_hermes_turn(text, history=history, session_id=session_id)
        except HermesChatError:
            append_audit("dashboard_chat_hermes_fallback", error="hermes_unavailable")

    from src.agents.orchestrator import chat_pipeline_local_fallback

    pipe = chat_pipeline_local_fallback(text, history=history, session_id=session_id)
    return FastChatResult(
        reply=pipe.reply,
        agent=pipe.agent,
        route=pipe.route,
        query_result=pipe.query_result,
        session_id=pipe.session_id,
        synthesized=pipe.synthesized,
        usage=pipe.usage,
    )
