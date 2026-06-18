"""Configurable scope gate — block off-topic before frontier models (0 tokens)."""

from __future__ import annotations

import re
from dataclasses import dataclass

_DEFAULT_GREETING = re.compile(
    r"^(hi|hello|hey|yo|salam|سلام|howdy|good\s+(morning|afternoon|evening))[\s!.?]*$",
    re.IGNORECASE,
)


@dataclass
class ScopeConfig:
    in_scope: re.Pattern[str]
    out_of_scope: re.Pattern[str]
    refusal: str
    greeting_reply: str
    help_reply: str
    greeting_only: re.Pattern[str] | None = None

    @classmethod
    def from_dict(cls, data: dict) -> ScopeConfig:
        greeting = data.get("greeting_only")
        return cls(
            in_scope=re.compile(data["in_scope"], re.IGNORECASE | re.VERBOSE),
            out_of_scope=re.compile(data["out_of_scope"], re.IGNORECASE | re.VERBOSE),
            refusal=str(data["refusal"]).strip(),
            greeting_reply=str(data["greeting_reply"]).strip(),
            help_reply=str(data["help_reply"]).strip(),
            greeting_only=re.compile(greeting, re.IGNORECASE) if greeting else _DEFAULT_GREETING,
        )


def evaluate_chat_scope(message: str, config: ScopeConfig) -> tuple[str | None, str]:
    """
    Return (static_reply, reason) if downstream models must NOT run.
    Return (None, "allowed") if in scope.
    """
    text = (message or "").strip()
    if not text:
        return "Empty message.", "empty"

    greeting_re = config.greeting_only or _DEFAULT_GREETING
    if greeting_re.match(text):
        return config.greeting_reply, "greeting"

    if re.match(r"^(help|\?|/help)\s*$", text, re.IGNORECASE):
        return config.help_reply, "help"

    if config.in_scope.search(text):
        return None, "allowed"

    if config.out_of_scope.search(text):
        return config.refusal, "out_of_scope"

    return config.refusal, "no_scope_signal"
