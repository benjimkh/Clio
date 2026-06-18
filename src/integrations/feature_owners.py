"""Owner routing snippets for feature bake context (0 LLM)."""

from __future__ import annotations

import re

from src.integrations.entity_query import _load_body
from src.integrations.markdown_sections import extract_markdown_section
from src.integrations.teams_index import lookup_teams

_OWNER_ROUTING_PATH = "References/Filmnet-KB/product-KB/ownership-and-approval.md"
_OWNERSHIP_MAP_PATH = "References/Filmnet-KB/knowledge/company/ownership-map.md"

_TOPIC_HINTS = (
    "subscription",
    "payment",
    "discount",
    "voucher",
    "cinema",
    "cdn",
    "transcode",
    "admin",
    "anouk",
    "anil",
    "mobile",
    "android",
    "ios",
    "kmp",
    "web",
    "frontend",
    "camila",
    "player",
    "playback",
    "vast",
    "recommendation",
    "watch",
    "continue",
)


def build_owners_context(idea: str, *, max_chars: int = 3200) -> str:
    """
    Tier-1 owner routing for PRD **Owners** section — from ownership-and-approval,
    ownership-map, and teams index keyword matches.
    """
    parts: list[str] = [
        "### Owner routing (mandatory for PRD Owners section)",
        "Use named owners from context below. If no match, write `TBD — verify with product`.",
        "",
    ]
    used = sum(len(p) for p in parts)

    for path, heading in (
        (_OWNER_ROUTING_PATH, "Owner Routing"),
        (_OWNER_ROUTING_PATH, "Approval Matrix For Product Specs"),
        (_OWNERSHIP_MAP_PATH, "Team Ownership"),
    ):
        body = _load_body(path)
        if not body:
            continue
        section = extract_markdown_section(body, heading) or body[:1400]
        block = f"#### {heading}\n{section.strip()}\n"
        if used + len(block) > max_chars - 400:
            break
        parts.append(block)
        used += len(block)

    idea_l = (idea or "").lower()
    hints = [h for h in _TOPIC_HINTS if h in idea_l]
    if not hints:
        hints = [t for t in re.findall(r"[a-z]{4,}", idea_l) if t not in {"filmnet", "feature", "like", "with"}][:4]

    team_lines: list[str] = []
    seen: set[str] = set()
    for hint in hints[:6]:
        for row in lookup_teams(hint, limit=2):
            name = str(row.get("name") or "")
            if not name or name in seen:
                continue
            seen.add(name)
            lead = str(row.get("lead") or "—")
            team_lines.append(f"- **{name}** — lead: {lead}")
            for own in (row.get("ownership") or [])[:2]:
                team_lines.append(f"  - {own[:160]}")

    if team_lines:
        block = "#### Teams index (idea keyword matches)\n" + "\n".join(team_lines) + "\n"
        if used + len(block) <= max_chars:
            parts.append(block)

    return "\n".join(parts).strip()[:max_chars]
