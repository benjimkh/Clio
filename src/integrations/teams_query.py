"""Tier-1 team / ownership queries — teams index lookup (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.teams_index import lookup_teams, teams_vault_path

_OWNERSHIP = re.compile(
    r"^\s*(?:who owns|who is responsible for|which team owns|which team handles|team for)\s+(.+?)\s*\??\s*$",
    re.I,
)
_TEAM_ABOUT = re.compile(r"^\s*(?:tell me about|what is|about)\s+(?:the\s+)?(.+?\s+team)\s*\??\s*$", re.I)


def parse_ownership_subject(question: str) -> str | None:
    q = (question or "").strip()
    m = _OWNERSHIP.match(q)
    if m:
        return m.group(1).strip()
    m = _TEAM_ABOUT.match(q)
    if m:
        return m.group(1).strip()
    return None


def is_team_query(question: str) -> bool:
    return parse_ownership_subject(question) is not None


def team_query_result(question: str) -> dict[str, Any] | None:
    subject = parse_ownership_subject(question)
    if not subject:
        return None

    matches = lookup_teams(subject, limit=3)
    if not matches:
        return None

    top = matches[0]
    name = str(top.get("name") or "")
    lead = str(top.get("lead") or "—")
    vault_path = teams_vault_path(name)
    source_path = str(top.get("vault_path") or "")
    source_file = source_path
    if source_path.startswith("Filmnet/"):
        source_file = "/".join(source_path.split("/")[1:])

    sections: list[dict[str, Any]] = []
    if lead and lead != "None":
        sections.append({"label": f"Lead — {lead}", "location": f"L{top.get('line', '')}", "community": None})
    for resp in (top.get("responsibilities") or [])[:4]:
        sections.append({"label": resp[:120], "location": "", "community": None})
    for own in (top.get("ownership") or [])[:3]:
        sections.append({"label": own[:120], "location": "", "community": None})

    headline = f"{name} — {lead}" if lead and lead != "None" else name
    if len(matches) > 1:
        headline = f"{name} (best match for «{subject}»)"

    documents: list[dict[str, Any]] = [
        {
            "source_file": f"Teams/{name}.md",
            "vault_path": vault_path,
            "sections": sections or [{"label": name, "location": "", "community": None}],
        }
    ]
    if source_path:
        documents.append(
            {
                "source_file": source_file or "teams-organization.md",
                "vault_path": source_path,
                "sections": sections[:3],
            }
        )

    return {
        "answer": f"(team query: {subject})",
        "headline": headline,
        "summary": {
            "algorithm": "team_index",
            "depth": 0,
            "starts": [subject],
            "node_count": len(sections),
            "team": name,
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "entity_query": True,
        "query_route": "team_index",
    }
