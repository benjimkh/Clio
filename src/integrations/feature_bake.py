"""Bake raw feature ideas → vault PRD + wireframes."""

from __future__ import annotations

import re
from typing import Any

from src.integrations.business_map_builder import _run_synth
from src.integrations.business_vault import slug_from_title, write_business_note
from src.integrations.filmnet_product_model import (
    FILMNET_VIEWER_MODEL,
    enrich_feature_idea_for_synth,
    filmnet_ux_baseline_snippet,
    ugc_drift_warning,
)
from src.integrations.gap_research_hints import (
    build_gap_research_plan,
    competitor_corpus_snippet,
)
from src.integrations.graphify_query_result import graphify_query_enriched
from src.integrations.prompt_loader import load_prompt
from src.integrations.query_synthesize import append_sources_footer, build_retrieval_context, resolve_synthesize_backend


class FeatureBakeError(RuntimeError):
    pass


FEATURE_GRAPHIFY_BUDGET = 2200
FEATURE_CONTEXT_MAX = 12_000
COMPETITOR_SNIPPET_MAX = 3500


def _business_retrieval_context(idea: str, *, max_chars: int = FEATURE_CONTEXT_MAX) -> tuple[str, dict[str, Any]]:
    """Ranked retrieval + competitor/gap corpus + tier-1 research checklist."""
    result = graphify_query_enriched(idea, budget=FEATURE_GRAPHIFY_BUDGET)
    result = dict(result)
    result["feature_mode"] = True
    ranked = build_retrieval_context(result, max_chars=max_chars // 2, max_docs=8, max_sections=6)
    competitor = competitor_corpus_snippet(max_chars=COMPETITOR_SNIPPET_MAX)
    checklist = build_gap_research_plan(idea)
    from src.integrations.feature_owners import build_owners_context

    owners = build_owners_context(idea, max_chars=3200)
    parts = [FILMNET_VIEWER_MODEL, filmnet_ux_baseline_snippet(), ranked]
    if owners:
        parts.append(owners)
    if competitor:
        parts.append(f"### Competitor & gap vault corpus\n{competitor}")
    parts.append(f"### Tier-1 gap research checklist\n{checklist}")
    combined = "\n\n".join(p for p in parts if p.strip())
    return combined.strip(), result


def _extract_title(idea: str, baked: str) -> str:
    for line in baked.splitlines():
        m = re.match(r"^#\s*Feature:\s*(.+)$", line.strip(), re.I)
        if m:
            return m.group(1).strip()[:120]
    return idea.strip()[:80] or "Untitled feature"


def bake_feature(
    idea: str,
    *,
    write_vault: bool = True,
    refresh_graphify: bool = True,
    consult_preview: bool = False,
    skip_clarify: bool = False,
) -> dict[str, Any]:
    idea = (idea or "").strip()
    if len(idea) < 5:
        raise FeatureBakeError("Feature idea too short")

    from src.integrations.feature_clarify import FeatureClarifyNeeded, assess_clarification

    if not skip_clarify:
        clarify = assess_clarification(idea)
        if clarify:
            raise FeatureClarifyNeeded(clarify, original_idea=idea)

    context, query_result = _business_retrieval_context(idea)
    if not context:
        raise FeatureBakeError("No business context — run backend-scan and business-map first")

    backend = resolve_synthesize_backend()
    if consult_preview:
        system = load_prompt("consult-feature-bake-system.md")
        route = "consult_feature_bake"
        max_tokens = 4000
        max_prompt_chars = 20_000
    else:
        system = load_prompt("feature-bake-system.md")
        route = "feature_bake"
        max_tokens = 3200
        max_prompt_chars = 18_000
    prompt = (
        f"Raw feature idea:\n{enrich_feature_idea_for_synth(idea)}\n\nRetrieved vault context:\n{context}"
    )
    from src.integrations.feature_bake_synth import synthesize_feature_bake

    try:
        baked = synthesize_feature_bake(
            prompt,
            system,
            backend=backend,
            route=route,
            max_tokens=max_tokens,
            max_prompt_chars=max_prompt_chars,
            timeout=300.0,
        )
    except Exception as exc:
        raise FeatureBakeError(str(exc)) from exc

    baked = ugc_drift_warning(idea, baked)
    from src.integrations.consult_evidence_lint import apply_evidence_lint
    from src.integrations.prd_linker import suggest_prd_link_metadata

    baked, evidence_lint = apply_evidence_lint(
        baked,
        query_result=query_result,
        retrieval_context=context,
        append_footer=True,
    )
    prd_links = suggest_prd_link_metadata(idea, baked, query_result=query_result)
    title = _extract_title(idea, baked)
    slug = slug_from_title(title)

    wireframe_assets: list[dict[str, str]] = []
    wireframe_error = ""
    wf_section = ""
    if consult_preview or write_vault:
        try:
            from src.integrations.feature_wireframes import (
                build_consult_preview_wireframes,
                build_feature_wireframes,
            )

            if consult_preview:
                wf_section, wireframe_assets = build_consult_preview_wireframes(
                    baked, idea=idea, title=title, slug=slug
                )
            else:
                baked, wireframe_assets = build_feature_wireframes(
                    baked, idea=idea, title=title, slug=slug
                )
        except Exception as exc:
            wireframe_error = str(exc)[:200]

    if consult_preview:
        from src.integrations.gap_research_fill import format_gap_closing_actions

        competitor_meta: dict[str, Any] = {"source": "deferred", "note": "consult preview"}
        if "Suggested actions to close gaps" not in baked:
            baked = f"{baked.rstrip()}\n\n{format_gap_closing_actions(idea)}\n"
    else:
        from src.integrations.competitor_analysis import append_competitor_analysis
        from src.integrations.gap_research_fill import append_gap_analysis

        baked, competitor_meta = append_competitor_analysis(
            idea, baked, retrieval_context=context, slug=slug
        )
        baked = append_gap_analysis(idea, baked, retrieval_context=context)

    if "## Sources" in baked or "**Sources**" in baked:
        reply = baked.strip()
    else:
        reply = append_sources_footer(baked, query_result, max_docs=8)

    if wf_section and consult_preview:
        reply = f"{reply.rstrip()}\n\n{wf_section}"
    if wireframe_assets:
        reply += f"\n\n_{len(wireframe_assets)} wireframe screen(s) below._"
    elif wireframe_error:
        reply += f"\n\n_Wireframes unavailable: {wireframe_error}_"

    vault_path = ""
    if consult_preview:
        reply += (
            "\n\n---\n"
            "_Use **Plan** to save PRD + wireframes to vault. "
            "When ready: **create tasks for this epic (drafts for now)** → Clio Approvals → Athena._"
        )
    if write_vault:
        link_lists = {
            k: v
            for k, v in prd_links.items()
            if v
        }
        row = write_business_note(
            f"Features/{slug}.md",
            baked,
            title=f"Feature: {title}",
            topic="features",
            tags=["feature", "prd"],
            metadata_lists=link_lists or None,
            refresh_graphify=refresh_graphify,
        )
        vault_path = row["vault_path"]
        reply += f"\n\n_Saved to `{vault_path}`_"
        if wireframe_assets:
            reply += (
                f"\n\n_{len(wireframe_assets)} wireframe PNG(s) under "
                f"`References/Business/Features/_assets/{slug}/`_"
            )

    return {
        "reply": reply,
        "title": title,
        "vault_path": vault_path,
        "wireframe_assets": wireframe_assets,
        "query_result": query_result,
        "usage_route": route,
        "baked_body": baked,
        "slug": slug,
        "competitor_meta": competitor_meta,
        "evidence_lint": evidence_lint.to_dict(),
        "prd_links": prd_links,
    }
