"""Business consultant fast path — natural language or Consult tab."""

from __future__ import annotations

from src.integrations.chat_types import FastChatResult
from src.integrations.consult_intents import (
    consult_usage_help,
    is_consult_intent,
    is_consult_prefix,
    parse_consult_question,
)
from src.integrations.query_chat import handle_consult_message

CONSULT_GRAPHIFY_BUDGET = 2500


def handle_consult_turn(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
    force: bool = False,
) -> FastChatResult:
    """Run consult pipeline — force=True skips intent check (Consult tab)."""
    text = (message or "").strip()
    question, explicit = parse_consult_question(text)
    if is_consult_prefix(text) and not explicit:
        return FastChatResult(reply=consult_usage_help(), agent="consult", route="help")
    if not force and not is_consult_intent(text):
        return FastChatResult(
            reply=consult_usage_help(),
            agent="consult",
            route="help",
        )
    if len(question) < 3:
        return FastChatResult(reply=consult_usage_help(), agent="consult", route="help")
    return _consult_result(question, history=history, session_id=session_id)


def try_handle_consult_prefix(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult | None:
    """Optional `consult:` alias before scope gate (power users)."""
    text = (message or "").strip()
    if not is_consult_prefix(text):
        return None
    question, explicit = parse_consult_question(text)
    if not explicit:
        return FastChatResult(reply=consult_usage_help(), agent="consult", route="help")
    if len(question) < 3:
        return FastChatResult(reply=consult_usage_help(), agent="consult", route="help")
    return _consult_result(question, history=history, session_id=session_id)


def try_handle_consult_chat(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult | None:
    """Auto-detect strategic questions in Ops chat (after scope gate)."""
    if not is_consult_intent(message):
        return None
    question, _ = parse_consult_question(message)
    return _consult_result(question, history=history, session_id=session_id)


def _consult_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult:
    result, sid = handle_consult_message(
        question,
        history=history,
        session_id=session_id,
        budget=CONSULT_GRAPHIFY_BUDGET,
    )
    result.session_id = sid
    return result
