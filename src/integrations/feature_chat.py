"""Feature baking — natural language or Plan tab."""

from __future__ import annotations

from src.integrations.chat_types import FastChatResult
from src.integrations.feature_bake import FeatureBakeError, bake_feature
from src.integrations.feature_intents import (
    feature_usage_help,
    is_feature_intent,
    is_feature_prefix,
    parse_feature_idea,
)


def handle_feature_turn(
    message: str,
    *,
    force: bool = False,
    session_id: str | None = None,
    history: list[dict[str, str]] | None = None,
) -> FastChatResult:
    """Bake feature — force=True for Plan tab (any non-empty message)."""
    text = (message or "").strip()
    idea, _ = parse_feature_idea(text)
    if is_feature_prefix(text) and len(idea) < 5:
        return FastChatResult(reply=feature_usage_help(), agent="feature", route="help")
    if not force and not is_feature_intent(text):
        return FastChatResult(reply=feature_usage_help(), agent="feature", route="help")
    if len(idea) < 5:
        return FastChatResult(reply=feature_usage_help(), agent="feature", route="help")
    return _bake(idea, session_id=session_id, history=history)


def try_handle_feature_chat(message: str) -> FastChatResult | None:
    """Auto-detect feature ideas in Ops chat."""
    if not is_feature_intent(message) and not is_feature_prefix(message):
        return None
    text = (message or "").strip()
    idea, explicit = parse_feature_idea(text)
    if explicit and len(idea) < 5:
        return FastChatResult(reply=feature_usage_help(), agent="feature", route="help")
    if len(idea) < 5:
        return None
    return _bake(idea)


def _bake(
    idea: str,
    *,
    session_id: str | None = None,
    history: list[dict[str, str]] | None = None,
) -> FastChatResult:
    from src.integrations.chat_session import load_session, record_feature_bake, record_turn, save_session

    sid, session = load_session(session_id)

    from src.integrations.feature_clarify import (
        FeatureClarifyNeeded,
        format_clarify_reply,
        merge_clarified_idea,
        store_pending_clarify,
    )

    clarified = merge_clarified_idea(session, idea)
    bake_idea = clarified or idea
    try:
        result = bake_feature(
            bake_idea,
            write_vault=True,
            refresh_graphify=True,
            skip_clarify=bool(clarified),
        )
    except FeatureClarifyNeeded as exc:
        store_pending_clarify(
            session,
            idea=exc.original_idea or idea,
            questions=exc.questions,
        )
        reply = format_clarify_reply(
            exc.questions,
            original_idea=exc.original_idea or idea,
        )
        record_turn(session, user=idea, assistant=reply, query_result=None)
        save_session(sid, session)
        return FastChatResult(
            reply=reply,
            agent="feature",
            route="feature_clarify",
            session_id=sid,
        )
    except FeatureBakeError as exc:
        return FastChatResult(
            reply=f"Could not plan that feature: {exc}",
            agent="feature",
            route="error",
            session_id=sid,
        )
    record_feature_bake(
        session,
        title=str(result.get("title") or ""),
        slug=str(result.get("slug") or ""),
        body=str(result.get("baked_body") or result.get("reply") or ""),
        idea=bake_idea,
        vault_path=str(result.get("vault_path") or ""),
    )
    record_turn(session, user=idea, assistant=result["reply"], query_result=result.get("query_result"))
    save_session(sid, session)
    return FastChatResult(
        reply=result["reply"],
        agent="feature",
        route="feature_bake",
        synthesized=True,
        query_result=result.get("query_result"),
        wireframe_assets=result.get("wireframe_assets") or [],
        session_id=sid,
    )
