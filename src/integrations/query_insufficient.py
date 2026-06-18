"""Detect thin or vague query answers that should trigger repo auto-analysis."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.codebase_repo_query import is_codebase_feature_query, resolve_repo_from_question
from src.integrations.entity_query import _load_body
from src.integrations.query_answer_cache import strip_sources_block

_VAGUE_PATTERNS = re.compile(
    r"\b(?:not\s+detailed|not\s+in\s+the\s+provided\s+context|does\s+not\s+contain\s+enough|"
    r"does\s+not\s+provide\s+specific\s+information|more\s+details?\s+about.*(?:are\s+)?needed|"
    r"would\s+be\s+found\s+in|more\s+information\s+(?:about|would)|"
    r"specific\s+features\s+(?:within|are)\s+not|insufficient\s+context|"
    r"cannot\s+determine|unable\s+to\s+determine|no\s+information\s+about)\b",
    re.I,
)

_REPO_KNOWLEDGE = re.compile(
    r"\b(?:features?|capabilities|functionality|repo|repository|codebase|service|"
    r"subscription|payment|grpc|api|endpoints?|implements?)\b",
    re.I,
)


def is_repo_knowledge_question(
    question: str,
    *,
    history: list[dict[str, str]] | None = None,
) -> bool:
    if resolve_repo_from_question(question, history=history):
        return True
    return bool(_REPO_KNOWLEDGE.search(question or ""))


def _bullet_count(text: str) -> int:
    return len(re.findall(r"^[-*]\s+\S", text or "", re.M))


def answer_is_insufficient(
    question: str,
    result: dict | None,
    reply: str,
    *,
    synthesized: bool,
    history: list[dict[str, str]] | None = None,
) -> bool:
    """True when Clio should analyze local backend clones instead of returning this answer."""
    if not is_repo_knowledge_question(question, history=history):
        return False

    body = strip_sources_block(reply or "").strip()
    if not body:
        return True

    if _VAGUE_PATTERNS.search(body):
        return True

    if is_codebase_feature_query(question, history=history):
        from src.integrations.codebase_repo_query import collect_feature_blocks, resolve_repo_from_question
        from src.integrations.markdown_sections import extract_markdown_section

        repo = resolve_repo_from_question(question, history=history)
        if repo is None:
            return False
        scan_body = _load_body(f"References/Business/Codebase/{repo.vault_slug()}.md")
        if not extract_markdown_section(scan_body or "", "Codebase reference"):
            return True
        if not extract_markdown_section(scan_body or "", "Code-analyzed features"):
            blocks = collect_feature_blocks(repo)
            feature_lines = 0
            for _vp, heading, content in blocks:
                if heading == "Feature Titles":
                    feature_lines = _bullet_count(content)
                    break
            if feature_lines < 5:
                return True
            if _bullet_count(body) < 5:
                return True

    if synthesized and len(body) < 160 and _bullet_count(body) < 3:
        return True

    docs = (result or {}).get("documents") or []
    if synthesized and docs and _bullet_count(body) < 4:
        return True

    return False


def insufficient_fallback(question: str, analyzed: dict[str, Any]) -> str:
    from src.integrations.backend_repo_analyze import resolve_related_repos

    repos = analyzed.get("repos") or [r.id for r in resolve_related_repos(question)]
    errors = analyzed.get("errors") or []
    reason = analyzed.get("reason") or ""
    lines = [
        "I couldn't produce a reliable answer from vault notes alone.",
        "",
        f"**Related repos:** {', '.join(f'`{r}`' for r in repos) if repos else '—'}",
    ]
    if errors:
        lines.append(f"**Analysis:** {'; '.join(errors)}")
    elif reason == "disabled":
        lines.append("**Tip:** set `CLIO_BACKEND_AUTO_ANALYZE=true` to enable auto repo analysis.")
    else:
        lines.append(
            "**Next:** Clio auto-loads **14B** when possible; or run `./run.sh 14b-load` / "
            "`./run.sh backend-analyze neptune/subscriptions` after `./run.sh backend-clone`."
        )
    return "\n".join(lines)
