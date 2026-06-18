"""Greeter runner — scope gate + optional Qwen handoff."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from forge_greeter.parser import parse_greeter_json
from forge_greeter.scope import ScopeConfig, evaluate_chat_scope
from forge_greeter.types import GreeterResult

IntentFn = Callable[[str], str]
LmStudioFn = Callable[..., str]
AuditFn = Callable[..., None]


@dataclass
class GreeterRuntime:
    scope: ScopeConfig
    system_prompt: str
    intent_from_text: IntentFn
    run_lmstudio: LmStudioFn
    append_audit: AuditFn
    model: str
    lmstudio_error_type: type[BaseException] = Exception


def static_fallback(message: str, runtime: GreeterRuntime) -> GreeterResult:
    static, reason = evaluate_chat_scope(message, runtime.scope)
    if reason == "greeting":
        return GreeterResult(
            reply=runtime.scope.greeting_reply,
            handoff=False,
            intent="greeting",
            summary=message,
        )
    if reason == "help":
        return GreeterResult(
            reply=runtime.scope.help_reply,
            handoff=False,
            intent="help",
            summary=message,
        )
    if static and reason in {"out_of_scope", "no_scope_signal", "empty"}:
        return GreeterResult(reply=static, handoff=False, intent="off_topic", summary=message)
    if reason == "allowed":
        return GreeterResult(
            reply=None,
            handoff=True,
            intent=runtime.intent_from_text(message),
            summary=message,
        )
    return GreeterResult(
        reply=runtime.scope.refusal,
        handoff=False,
        intent="off_topic",
        summary=message,
    )


def scope_gate(message: str, runtime: GreeterRuntime) -> GreeterResult | None:
    static, reason = evaluate_chat_scope(message, runtime.scope)
    if reason == "allowed":
        return None
    intent = {"greeting": "greeting", "help": "help"}.get(reason, "off_topic")
    runtime.append_audit("greeter_scope_gate", reason=reason, used_llm=False)
    return GreeterResult(
        reply=static or runtime.scope.refusal,
        handoff=False,
        intent=intent,
        summary=message,
    )


def run_greeter(
    message: str,
    runtime: GreeterRuntime,
    *,
    history: list[dict[str, str]] | None = None,
) -> GreeterResult:
    text = (message or "").strip()
    gated = scope_gate(text, runtime)
    if gated:
        return gated

    try:
        raw = runtime.run_lmstudio(
            text,
            system=runtime.system_prompt,
            history=history,
            model=runtime.model,
            max_tokens=400,
            agent="greeter",
        )
    except runtime.lmstudio_error_type:
        runtime.append_audit("greeter_fallback", reason="lmstudio_down")
        return static_fallback(text, runtime)

    parsed = parse_greeter_json(raw)
    if not parsed:
        intent = runtime.intent_from_text(text)
        runtime.append_audit("greeter_handoff_fallback", intent=intent, used_llm=True)
        return GreeterResult(
            reply=None,
            handoff=True,
            intent=intent,
            summary=text,
            used_llm=True,
        )

    intent = str(parsed.get("intent") or "claude_analyze")
    handoff = bool(parsed.get("handoff"))
    reply = parsed.get("reply")
    summary = str(parsed.get("summary") or text)

    if not handoff and reply:
        runtime.append_audit("greeter_reply", intent=intent, used_llm=True)
        return GreeterResult(
            reply=str(reply),
            handoff=False,
            intent=intent,
            summary=summary,
            used_llm=True,
        )

    runtime.append_audit("greeter_handoff", intent=intent, used_llm=True)
    return GreeterResult(
        reply=None,
        handoff=True,
        intent=intent,
        summary=summary,
        used_llm=True,
    )
