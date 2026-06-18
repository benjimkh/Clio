"""Chat fast path — natural-language entity corrections."""

from __future__ import annotations

from src.integrations.chat_types import FastChatResult
from src.integrations.entity_correction import (
    apply_entity_correction,
    apply_patch_confirmation,
    is_correction_message,
    is_patch_confirmation,
)


def try_handle_entity_correction(
    message: str,
    *,
    history: list[dict[str, str]] | None = None,
    session_id: str | None = None,
) -> FastChatResult | None:
    text = (message or "").strip()
    if not text:
        return None

    if is_patch_confirmation(text):
        result = apply_patch_confirmation(session_id=session_id)
        patch = result.get("result") or {}
        return FastChatResult(
            reply=result["reply"],
            agent="clio",
            route="correction_patch" if result.get("ok") else "help",
            session_id=result.get("session_id"),
            query_result={"vault_path": patch.get("vault_path")} if patch.get("vault_path") else None,
        )

    if not is_correction_message(text):
        return None

    result = apply_entity_correction(text, session_id=session_id, history=history)
    override = result.get("override") or {}
    return FastChatResult(
        reply=result["reply"],
        agent="clio",
        route="correction" if result.get("ok") else "help",
        session_id=result.get("session_id"),
        query_result={
            "correction": bool(result.get("ok")),
            "entity_key": result.get("entity_key"),
            "approval_id": result.get("approval_id"),
            "corrected_name": result.get("corrected_name"),
            "vault_path": override.get("vault_path"),
        },
    )
