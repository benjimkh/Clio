"""Feature baking intent — natural language or optional `feature:` alias."""

from __future__ import annotations

import re

_FEATURE_PREFIX = re.compile(r"^\s*(?:/)?feature(?:\s*:\s*|\s+)(.+)$", re.I | re.S)
_FEATURE_BARE = re.compile(r"^\s*(?:/)?feature\s*$", re.I)

_FEATURE_STRONG = re.compile(
    r"\b(?:"
    r"prd|product spec|feature spec|user stor(?:y|ies)|acceptance criteria|"
    r"jira epic|epic and stor|bake (?:this|a feature)|turn (?:this|it) into a feature|"
    r"plan(?:ning|ing)? to add|plan (?:a |the )?feature|design (?:a |the )?feature|"
    r"write a spec|draft a spec|new feature|feature idea|build a feature|ship a feature|"
    r"named\s+\w+|feature called|reels?|short[\s-]?form|vertical video"
    r")\b",
    re.I,
)

_FEATURE_PRODUCT = re.compile(
    r"^(?:please\s+|can you\s+)?"
    r"(?:I want to|we need to|we should|let'?s)\s+"
    r"(?:add|build|create|ship|launch|introduce)\s+(.+)$",
    re.I | re.S,
)


def parse_feature_idea(message: str) -> tuple[str, bool]:
    """Return (idea text, explicit_prefix). Strips optional `feature:` alias."""
    text = (message or "").strip()
    match = _FEATURE_PREFIX.match(text)
    if match:
        return (match.group(1) or "").strip(), True
    return _normalize_idea(text), False


def _normalize_idea(text: str) -> str:
    t = text.strip()
    for pattern in (
        r"^(?:please\s+)?(?:can you\s+)?(?:help me\s+)?",
        r"^(?:bake|plan|design|draft|write)\s+(?:a\s+)?(?:feature|spec|prd)\s+(?:for|about)?\s*",
        r"^(?:turn this into|make this into)\s+(?:a\s+)?(?:feature|spec|prd)\s*:?\s*",
    ):
        t = re.sub(pattern, "", t, flags=re.I).strip()
    m = _FEATURE_PRODUCT.match(t)
    if m:
        return m.group(1).strip()
    return t


def is_feature_prefix(message: str) -> bool:
    text = (message or "").strip()
    return bool(_FEATURE_PREFIX.match(text) or _FEATURE_BARE.match(text))


def is_feature_intent(message: str) -> bool:
    """True when message should bake a feature (ops auto-route or Plan tab)."""
    text = (message or "").strip()
    if len(text) < 12:
        return False
    idea, explicit = parse_feature_idea(text)
    if explicit:
        return len(idea) >= 5
    if _FEATURE_STRONG.search(text):
        return len(idea) >= 8
    if _FEATURE_PRODUCT.match(text):
        return len(idea) >= 8
    return False


def feature_usage_help() -> str:
    return (
        "Describe the feature in plain language — Clio will draft a vault PRD with wireframes.\n\n"
        "Examples:\n"
        "• Offline download for subscribers on mobile\n"
        "• Family sharing plan with parental controls\n"
        "• Bake a PRD for watch-party with friends"
    )
