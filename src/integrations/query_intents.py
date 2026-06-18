"""Deterministic query intent detection — shared by chat, Ops, Graph tab."""

from __future__ import annotations

import re

from src.integrations.entity_query import extract_person_name
from src.integrations.graphify_bridge import is_available
from src.integrations.query_router import (
    _DOC_TOKEN,
    _TICKET,
)

_QUERY_WORDS = re.compile(
    r"\b(?:who|what|where|how|why|when|tell|about|explain|describe|find|show|role|ticket|labels?)\b|"
    r"(?:کی(?:ه|ست)?|چی(?:ه|ست)?|کجا|چطور|چرا|درباره)",
    re.I,
)


def is_query_intent(text: str) -> bool:
    """True when message should go through route_query (tier-1, no LLM)."""
    q = (text or "").strip()
    if len(q) < 3:
        return False

    if extract_person_name(q):
        return True
    if _TICKET.search(q):
        return True
    if _DOC_TOKEN.search(q):
        return True
    if _QUERY_WORDS.search(q):
        return True
    if is_available() and len(q) >= 8:
        return True
    return False
