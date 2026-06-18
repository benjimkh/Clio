"""Claude-powered gap analysis for feature bake / consult preview."""

from __future__ import annotations

import re

from src.config import get_settings
from src.integrations.claude_code import ClaudeCodeError, run_claude
from src.integrations.filmnet_product_model import filmnet_ux_baseline_snippet
from src.integrations.gap_research_hints import (
    build_gap_research_plan,
    competitor_corpus_snippet,
    format_gap_closing_actions,
)
from src.integrations.prompt_loader import load_prompt

_LLM_GAP_SECTION = re.compile(
    r"^##\s+Gap-filling research plan\b.*?^(?=##\s|\Z)",
    re.I | re.M | re.S,
)
_OPEN_QUESTIONS = re.compile(
    r"^##\s+Open questions\b.*?^(?=##\s|\Z)",
    re.I | re.M | re.S,
)


def strip_llm_gap_sections(body: str) -> str:
    """Remove thin gap-plan sections — Claude replaces them."""
    text = _LLM_GAP_SECTION.sub("", body or "")
    return text.strip()


def _extract_open_questions(prd_body: str) -> str:
    match = _OPEN_QUESTIONS.search(prd_body or "")
    return match.group(0).strip() if match else ""


def _build_gap_context(idea: str, prd_body: str, *, retrieval_context: str) -> str:
    from src.integrations.competitor_intel import combined_local_context, intel_context_snippet

    intel = intel_context_snippet(max_chars=2500)
    parts = [
        "### Filmnet UX baseline\n" + filmnet_ux_baseline_snippet(max_chars=3500),
        "### Structured competitor intel (cache)\n" + (intel or "_(run competitor-scan once with Claude)_"),
        "### Competitor & gap vault corpus\n" + (competitor_corpus_snippet(max_chars=3500) or "_(none in vault)_"),
        "### Prior learnings\n" + (combined_local_context(max_chars=2500) or "_(none)_"),
        "### Research hints (for you — do not echo as a to-do list)\n" + build_gap_research_plan(idea),
    ]
    open_q = _extract_open_questions(prd_body)
    if open_q:
        parts.append(f"### Open questions from PRD draft\n{open_q}")
    if retrieval_context.strip():
        parts.append(f"### Retrieved vault context\n{retrieval_context[:9000]}")
    return "\n\n".join(parts)


def fill_feature_gaps_with_claude(
    idea: str,
    prd_body: str,
    *,
    retrieval_context: str = "",
) -> str:
    """Run Claude to produce filled gap analysis markdown."""
    settings = get_settings()
    system = load_prompt("gap-research-fill-system.md")
    context = _build_gap_context(idea, prd_body, retrieval_context=retrieval_context)
    prompt = (
        f"Feature idea:\n{idea.strip()}\n\n"
        f"PRD draft (may be incomplete on gaps):\n{prd_body.strip()[:12000]}\n\n"
        f"Supporting context:\n{context[:14000]}"
    )
    return run_claude(
        prompt,
        system_append=system,
        max_budget_usd=settings.clio_gap_fill_budget_usd,
        timeout=settings.clio_gap_fill_timeout_sec,
        usage_agent="business",
        usage_route="gap_fill_claude",
    )


def append_gap_analysis(
    idea: str,
    prd_body: str,
    *,
    retrieval_context: str = "",
) -> str:
    """
    Append Claude gap analysis to PRD, or fall back to tier-1 action checklist.
    """
    body = strip_llm_gap_sections(prd_body)
    settings = get_settings()
    if settings.clio_gap_fill_claude:
        try:
            gap = fill_feature_gaps_with_claude(
                idea,
                body,
                retrieval_context=retrieval_context,
            )
            if gap.strip():
                return f"{body.rstrip()}\n\n{gap.strip()}\n"
        except ClaudeCodeError:
            pass
    if "Suggested actions to close gaps" in body:
        return body
    return f"{body.rstrip()}\n\n{format_gap_closing_actions(idea)}\n"
