"""Live competitor fetch + Claude analysis for feature bake."""

from __future__ import annotations

from typing import Any

from src.config import get_settings
from src.integrations.claude_code import ClaudeCodeError, run_claude
from src.integrations.competitor_research import fetch_competitor_pages, load_competitor_config
from src.integrations.gap_research_hints import competitor_corpus_snippet, suggest_competitors
from src.integrations.prompt_loader import load_prompt


def fetch_live_competitor_context(idea: str, *, max_peers: int = 3) -> str:
    """Tier-1 fetch public pages for peers relevant to this idea."""
    cfg = load_competitor_config()
    seeds = {str(c.get("id") or ""): c for c in (cfg.get("seed_competitors") or []) if isinstance(c, dict)}
    ranked = suggest_competitors(idea)
    blocks: list[str] = []
    for row in ranked[:max_peers]:
        cid = row.get("id") or ""
        comp = seeds.get(cid)
        if not comp:
            continue
        result = fetch_competitor_pages(comp)
        blocks.append(f"### Live fetch: {row.get('name')} ({row.get('domain')})\n")
        blocks.append(f"_Why relevant:_ {row.get('reason', '')}\n")
        for page in result.get("pages") or []:
            url = page.get("url") or ""
            blocks.append(f"**{url}**")
            if page.get("error"):
                blocks.append(f"_Fetch error: {page.get('error')}_\n")
            else:
                excerpt = str(page.get("excerpt") or "")[:2500]
                blocks.append(excerpt or "_(empty)_")
            blocks.append("")
    return "\n".join(blocks).strip()


def analyze_competitors_for_feature(
    idea: str,
    *,
    prd_draft: str = "",
    retrieval_context: str = "",
) -> str:
    """Claude competitive analysis using live fetch + vault corpus."""
    settings = get_settings()
    live = fetch_live_competitor_context(idea)
    vault = competitor_corpus_snippet(max_chars=4000)
    system = load_prompt("competitor-analysis-system.md")
    prompt = (
        f"Feature idea:\n{idea.strip()}\n\n"
        f"PRD draft (if any):\n{(prd_draft or '')[:8000]}\n\n"
        f"Live competitor excerpts:\n{live or '_(live fetch unavailable — use vault + public knowledge carefully)_'}\n\n"
        f"Vault competitor corpus:\n{vault or '_(none)_'}\n\n"
        f"Filmnet retrieval context:\n{retrieval_context[:6000]}"
    )
    return run_claude(
        prompt,
        system_append=system,
        max_budget_usd=settings.clio_competitor_analysis_budget_usd,
        timeout=settings.clio_competitor_analysis_timeout_sec,
        usage_agent="business",
        usage_route="competitor_analysis_claude",
    )


def append_competitor_analysis(
    idea: str,
    prd_body: str,
    *,
    retrieval_context: str = "",
    slug: str = "",
) -> tuple[str, dict[str, Any]]:
    """Append competitor section; Claude when enabled, else local intel + LM."""
    settings = get_settings()
    meta: dict[str, Any] = {"source": "none"}
    analysis = ""
    if settings.clio_competitor_analysis_claude:
        try:
            analysis = analyze_competitors_for_feature(
                idea,
                prd_draft=prd_body,
                retrieval_context=retrieval_context,
            )
            if analysis.strip():
                meta = {"source": "claude", "chars": len(analysis)}
        except ClaudeCodeError as exc:
            meta = {"source": "error", "error": str(exc)[:200]}
    else:
        from src.integrations.competitor_intel import local_competitor_analysis

        try:
            analysis = local_competitor_analysis(
                idea,
                prd_draft=prd_body,
                retrieval_context=retrieval_context,
            )
            if analysis.strip():
                meta = {"source": "local_llm", "chars": len(analysis)}
        except Exception as exc:
            meta = {"source": "error", "error": str(exc)[:200]}

    if not analysis.strip():
        return prd_body, meta

    vault_path = persist_competitor_learning(idea, analysis, slug=slug)
    if vault_path:
        meta["learning_vault_path"] = vault_path
    body = prd_body.rstrip()
    if "## Gap analysis" in body:
        body = body.replace("## Gap analysis", f"{analysis.strip()}\n\n## Gap analysis", 1)
    else:
        body = f"{body}\n\n{analysis.strip()}\n"
    return body, meta


def persist_competitor_learning(idea: str, analysis: str, *, slug: str = "") -> str:
    """Save Claude competitor analysis for reuse in future consults."""
    from src.integrations.business_vault import slug_from_title, write_business_note

    text = (analysis or "").strip()
    if not text:
        return ""
    note_slug = slug or slug_from_title(idea[:80]) or "feature"
    row = write_business_note(
        f"Learnings/competitor-{note_slug}.md",
        text,
        title=f"Competitor analysis: {idea[:72]}",
        topic="learnings",
        tags=["competitor", "claude", "feature-bake"],
        refresh_graphify=False,
    )
    return str(row.get("vault_path") or "")
