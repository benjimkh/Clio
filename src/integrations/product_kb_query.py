"""Tier-1 product KB — admin surfaces, ownership, Anouk/Anil rules (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.entity_query import _load_body
from src.integrations.markdown_sections import extract_markdown_section

_ADMIN_TOPICS = re.compile(
    r"\b(?:admin\s+panel|admin\s+panels|backoffice|anouk|anil)\b",
    re.I,
)
_OWNERSHIP = re.compile(
    r"\b(?:ownership|owner|who\s+owns|which\s+team|approval|approvals?|rbac|permission)\b",
    re.I,
)
_RULES = re.compile(
    r"\b(?:rules?|auth(?:orization)?|casl|acl|access\s+control)\b",
    re.I,
)
_DETAIL = re.compile(
    r"\b(?:more\s+details?|tell\s+me\s+more|gimme\s+more|give\s+me\s+more|expand|elaborate)\b",
    re.I,
)
_HANDLED = re.compile(r"\bhow\b.+\b(?:handled|works?|managed)\b", re.I)

_PACKAGES: dict[str, tuple[str, list[tuple[str, tuple[str, ...] | None]]]] = {
    "admin_ownership": (
        "Admin ownership & approval",
        [
            (
                "References/Filmnet-KB/product-KB/ownership-and-approval.md",
                (
                    "Default Rule",
                    "Owner Routing",
                    "Approval Matrix For Product Specs",
                    "Product Agent Checklist",
                ),
            ),
            (
                "References/Filmnet-KB/knowledge/company/ownership-map.md",
                ("Team Ownership",),
            ),
            (
                "References/Filmnet-KB/product-KB/product-surfaces.md",
                ("Admin And Backoffice Surfaces",),
            ),
        ],
    ),
    "anouk_anil": (
        "Anouk & Anil admin panels",
        [
            (
                "References/Filmnet-KB/knowledge/source-code-discovery/neptune-anouk.md",
                (
                    "Summary",
                    "Authentication / Authorization",
                    "API Architecture",
                    "Service Prefixes",
                    "Main Admin Areas",
                ),
            ),
            (
                "References/Filmnet-KB/knowledge/source-code-discovery/scrat-anil.md",
                (
                    "Summary",
                    "Authentication / Authorization",
                    "Main Admin Areas",
                    "API Modules",
                ),
            ),
            (
                "References/Filmnet-KB/product-KB/workflows/content-publishing.md",
                ("Summary", "Systems Involved", "Current Known Flow", "Product Risks"),
            ),
            (
                "References/Filmnet-KB/product-KB/product-surfaces.md",
                ("Admin And Backoffice Surfaces",),
            ),
        ],
    ),
}


def _recent_product_kb_package(history: list[dict[str, str]] | None) -> str | None:
    if not history:
        return None
    for turn in reversed(history[-8:]):
        content = (turn.get("content") or "").lower()
        if "anouk & anil admin panels" in content or (
            "anouk" in content and "anil" in content and "authentication" in content
        ):
            return "anouk_anil"
        if "admin ownership" in content or "approval matrix" in content:
            return "admin_ownership"
        if turn.get("role") == "user":
            pkg = classify_product_kb_query(content, history=None)
            if pkg:
                return pkg
    return None


def classify_product_kb_query(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> str | None:
    q = question or ""
    ql = q.lower()
    mentions_admin = bool(_ADMIN_TOPICS.search(q))
    mentions_ownership = bool(_OWNERSHIP.search(q))
    mentions_rules = bool(_RULES.search(q))
    mentions_detail = bool(_DETAIL.search(q))

    if ("anouk" in ql or "anil" in ql) and (mentions_rules or mentions_ownership or mentions_detail):
        return "anouk_anil"
    if mentions_admin and (mentions_ownership or _HANDLED.search(q)):
        return "admin_ownership"
    if mentions_admin and mentions_rules:
        return "anouk_anil"
    if mentions_detail and history:
        return _recent_product_kb_package(history)
    if history and _recent_product_kb_package(history) and len(q.strip()) < 140:
        return _recent_product_kb_package(history)
    return None


def is_product_kb_query(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    return classify_product_kb_query(question, history=history) is not None


def _collect_kb_blocks(package_key: str) -> list[tuple[str, str, str]]:
    title, paths = _PACKAGES[package_key]
    blocks: list[tuple[str, str, str]] = []
    seen: set[tuple[str, str]] = set()
    for vault_path, headings in paths:
        body = _load_body(vault_path)
        if not body:
            continue
        use_headings = headings or tuple(
            m.group(1).strip()
            for m in re.finditer(r"^##\s+(.+?)\s*$", body, re.M)
            if m.group(1).strip().lower() not in {"repository", "confirmed from code"}
        )
        for heading in use_headings:
            content = extract_markdown_section(body, heading)
            if not content or len(content.strip()) < 8:
                continue
            key = (heading.lower(), re.sub(r"\s+", " ", content.lower())[:240])
            if key in seen:
                continue
            seen.add(key)
            blocks.append((vault_path, heading, content.strip()))
    return blocks


def format_product_kb_answer(package_key: str, blocks: list[tuple[str, str, str]]) -> str:
    title, _ = _PACKAGES[package_key]
    lines = [f"**{title}** — from Filmnet KB:", ""]
    for vault_path, heading, content in blocks:
        lines.append(f"### {heading}")
        lines.append(content)
        lines.append("")
        lines.append(f"_Source: `{vault_path}`_")
        lines.append("")
    return "\n".join(lines).strip()


def try_product_kb_result(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> dict[str, Any] | None:
    package_key = classify_product_kb_query(question, history=history)
    if not package_key:
        return None

    blocks = _collect_kb_blocks(package_key)
    if not blocks:
        return None

    answer = format_product_kb_answer(package_key, blocks)
    if len(answer.strip()) < 120:
        return None

    title, _ = _PACKAGES[package_key]
    documents: list[dict[str, Any]] = []
    for vault_path, heading, content in blocks[:10]:
        documents.append(
            {
                "vault_path": vault_path,
                "source_file": vault_path.rsplit("/", 1)[-1],
                "sections": [{"label": f"{heading}: {content[:280]}", "location": ""}],
            }
        )

    return {
        "answer": answer,
        "tier1_answer": answer,
        "skip_synthesize": True,
        "headline": title,
        "summary": {
            "algorithm": "product_kb",
            "package": package_key,
            "section_count": len(blocks),
        },
        "documents": documents,
        "graph": {"nodes": [], "edges": [], "matched": 0, "total_parsed": 0},
        "query_route": "product_kb",
    }


def resolve_product_kb_turn(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> tuple[dict[str, Any], str, dict[str, Any] | None] | None:
    hit = try_product_kb_result(question, history=history)
    if hit is None:
        return None
    return hit, str(hit["tier1_answer"]), None
