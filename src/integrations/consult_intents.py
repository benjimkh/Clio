"""Business consultant intent — strategic questions over Filmnet-KB + vault."""

from __future__ import annotations

import re

_CONSULT_PREFIX = re.compile(r"^\s*(?:/)?consult(?:\s*:\s*|\s+)(.+)$", re.I | re.S)
_CONSULT_BARE = re.compile(r"^\s*(?:/)?consult\s*$", re.I)

_CONSULT_STRATEGIC = re.compile(
    r"\b(?:"
    r"recommend(?:ation|ations|ed|s)?|strategy|strategic|trade[\s-]?offs?|prioriti[sz]e|priorit(?:y|ies)|"
    r"roadmap|business\s+case|should\s+we|pros?\s+and\s+cons?|compare\s+options?|"
    r"advis(?:e|ory|ory)?|consult(?:ant|ing)?|go[\s-]?to[\s-]?market|gtm|pricing|competitive|"
    r"risks?|opportunit(?:y|ies)|investment|market(?:ing)?|positioning|monetiz(?:e|ation)|"
    r"growth|okr|kpis?|decision|options?\s+for|what\s+(?:would|should)\s+we|"
    r"how\s+should\s+we|best\s+approach|next\s+steps?"
    r")\b",
    re.I,
)


def parse_consult_question(message: str) -> tuple[str, bool]:
    """
    Return (question, explicit_prefix).

    Strips `consult:` / `/consult` prefix when present.
    """
    text = (message or "").strip()
    match = _CONSULT_PREFIX.match(text)
    if match:
        return (match.group(1) or "").strip(), True
    return text, False


def is_consult_intent(message: str) -> bool:
    """True when message should use consult retrieve-then-synthesize."""
    text = (message or "").strip()
    if len(text) < 8:
        return False

    question, explicit = parse_consult_question(text)
    if explicit:
        return len(question) >= 3

    return bool(_CONSULT_STRATEGIC.search(question))


def is_consult_prefix(message: str) -> bool:
    text = (message or "").strip()
    return bool(_CONSULT_PREFIX.match(text) or _CONSULT_BARE.match(text))


def consult_usage_help() -> str:
    return (
        "Ask a strategic question or describe a new feature in plain language.\n"
        "Answers are grounded in **Filmnet.ir / VOD app UX** (Camila, Indra, KMP, Carla) — "
        "today's product first, then the delta.\n\n"
        "Examples:\n"
        "• What are the tradeoffs for prioritizing mobile vs TV?\n"
        "• We are planning Shorts — vertical reels with likes and episode lists\n"
        "• Recommend next steps for Filmnet go-to-market"
    )
