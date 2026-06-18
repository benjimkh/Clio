"""Ask clarifying questions before a vague feature bake."""

from __future__ import annotations

import re
from typing import Any

from src.config import get_settings
from src.integrations.claude_code import ClaudeCodeError, run_claude
from src.integrations.prompt_loader import load_prompt

_SURFACE_MARKERS = re.compile(r"\b(?:camila|indra|kmp|carla|mobile|android|ios|web|tv|anouk|anil)\b", re.I)
_SCOPE_MARKERS = re.compile(r"\b(?:mvp|phase|v1|only|first|later|subscribe|svod|free|ads)\b", re.I)
_PAYMENT_MARKERS = re.compile(
    r"\b(?:payment|subscription|discount|voucher|billing|cinema\s+online|paywall)\b",
    re.I,
)
_ADMIN_MARKERS = re.compile(r"\b(?:admin|rbac|permission|acl|privileged|backoffice)\b", re.I)


class FeatureClarifyNeeded(Exception):
    """Raised when bake should pause for user answers."""

    def __init__(self, questions: str, *, original_idea: str = "") -> None:
        self.questions = questions
        self.original_idea = original_idea
        super().__init__(questions)


def _playbook_clarify_questions(idea: str) -> list[str]:
    """Tier-1 questions aligned with product-agent-playbook stop rules."""
    text = (idea or "").strip()
    qs: list[str] = []
    if not _SURFACE_MARKERS.search(text):
        qs.append(
            "Which **Filmnet surface** owns MVP — Camila (web), Indra (Android/TV), KMP, Carla, or admin?"
        )
    if _PAYMENT_MARKERS.search(text) and not re.search(
        r"\b(?:neptune/subscriptions|filmnet-vod/payment|saman|vandar)\b", text, re.I
    ):
        qs.append(
            "Which **payment/subscription boundary** applies — `neptune/subscriptions`, "
            "`filmnet-vod/payment`, or both? Who approves (Marketing + Kamran per ownership matrix)?"
        )
    if _ADMIN_MARKERS.search(text) and not re.search(r"\b(?:anouk|anil|v2 admin)\b", text, re.I):
        qs.append(
            "Which **admin panel** (Anil, Anouk, V2) and what **approval/audit policy** applies for RBAC changes?"
        )
    if "like youtube" in text.lower() or "like instagram" in text.lower() or "like reels" in text.lower():
        if not _SCOPE_MARKERS.search(text):
            qs.append(
                "For YouTube/Reels references: confirm **watch-only** UX (no user upload) and what ships in **v1** vs later?"
            )
    if len(text) < 80 and not _SCOPE_MARKERS.search(text):
        qs.append("What is explicitly **in MVP (v1)** vs deferred to a later phase?")
    return qs[:4]


def _heuristic_needs_clarify(idea: str) -> bool:
    text = (idea or "").strip()
    if len(text) < 25:
        return True
    if _playbook_clarify_questions(text):
        return True
    return False


def _format_heuristic_clarify(idea: str) -> str:
    qs = _playbook_clarify_questions(idea)
    if not qs:
        qs = [
            "Which client surface is MVP?",
            "What is in scope for v1 vs later?",
            "Confirm this is **viewer/catalog** behaviour, not user uploads.",
        ]
    numbered = "\n".join(f"{i}. {q}" for i, q in enumerate(qs, start=1))
    return f"## Clarifications needed\n\n{numbered}"


def assess_clarification(idea: str) -> str | None:
    """
    Return clarification markdown, or None if clear enough to bake.
    Uses Claude when enabled; heuristics gate the call.
    """
    idea = (idea or "").strip()
    if len(idea) < 5:
        return "## Clarifications needed\n\n1. What feature should Filmnet add, in one sentence?\n2. Which client surface is MVP (Camila, Indra, KMP, Carla)?"

    settings = get_settings()
    if not settings.clio_feature_clarify_claude:
        if _heuristic_needs_clarify(idea):
            return _format_heuristic_clarify(idea)
        return None

    if not _heuristic_needs_clarify(idea) and len(idea) > 120:
        return None

    system = load_prompt("feature-clarify-system.md")
    try:
        out = run_claude(
            f"Feature idea:\n{idea}",
            system_append=system,
            max_budget_usd=settings.clio_feature_clarify_budget_usd,
            timeout=60.0,
            usage_agent="business",
            usage_route="feature_clarify_claude",
        ).strip()
    except ClaudeCodeError:
        if _heuristic_needs_clarify(idea):
            return _format_heuristic_clarify(idea)
        return None

    if out.upper().startswith("CLEAR"):
        return None
    if "## Clarifications" in out or re.search(r"^\s*1[\.)]", out, re.M):
        return out if out.startswith("##") else f"## Clarifications needed\n\n{out}"
    return None


def merge_clarified_idea(session: dict[str, Any], user_reply: str) -> str | None:
    """If session has pending clarification, merge original idea + user answers."""
    pending = session.get("pending_feature_clarify")
    if not pending:
        return None
    original = str(pending.get("idea") or "").strip()
    answers = (user_reply or "").strip()
    session.pop("pending_feature_clarify", None)
    if not original:
        return answers or None
    return f"{original}\n\nUser clarifications:\n{answers}"


def store_pending_clarify(session: dict[str, Any], *, idea: str, questions: str) -> None:
    session["pending_feature_clarify"] = {"idea": idea, "questions": questions}


def format_clarify_reply(questions: str, *, original_idea: str = "") -> str:
    intro = (
        "I need a bit more detail before baking this feature for Filmnet "
        "(surfaces, MVP scope, entitlement). Please answer:"
    )
    return f"{intro}\n\n{questions.strip()}\n\n_Reply in the same chat — I'll merge your answers and bake._"
