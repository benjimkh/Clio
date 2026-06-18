"""Structured competitor intel — Claude rebuild once, local model reads cache + Learnings."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Any

from src.config import get_settings
from src.integrations.business_vault import read_business_notes, write_business_note
from src.integrations.cache_store import append_audit, read_cache, write_cache
from src.integrations.claude_code import ClaudeCodeError, run_claude
from src.integrations.competitor_research import fetch_competitor_pages, load_competitor_config
from src.integrations.prompt_loader import load_prompt

INTEL_CACHE = "competitor_intel.json"
INTEL_INDEX = "Learnings/Competitor-Intel-Index.md"

_GAP = re.compile(r"---GAP---\s*(.*?)\s*---REC---", re.S)
_REC = re.compile(r"---REC---\s*(.*?)\s*---INTEL_JSON---", re.S)
_INTEL_JSON = re.compile(r"---INTEL_JSON---\s*(.*?)\s*\Z", re.S)


def load_intel() -> dict[str, Any]:
    data = read_cache(INTEL_CACHE)
    return data if isinstance(data, dict) else {}


def save_intel(payload: dict[str, Any]) -> None:
    payload.setdefault("updated_at", datetime.now(timezone.utc).replace(microsecond=0).isoformat())
    write_cache(INTEL_CACHE, payload)
    append_audit("competitor_intel_saved", source=payload.get("source", "unknown"))


def intel_context_snippet(*, max_chars: int = 4500) -> str:
    """Structured facts for local LLM / gap fill — no Claude."""
    intel = load_intel()
    if not intel:
        return ""
    parts = [
        f"_Intel cache updated: {intel.get('updated_at', '?')} · source: {intel.get('source', '?')}_",
        str(intel.get("parity_summary") or "").strip(),
    ]
    top_gaps = intel.get("top_gaps") or []
    if top_gaps:
        parts.append("**Top gaps:** " + "; ".join(str(g) for g in top_gaps[:8]))
    for comp in (intel.get("competitors") or [])[:6]:
        if not isinstance(comp, dict):
            continue
        caps = comp.get("capabilities") or []
        gaps = comp.get("gaps_vs_filmnet") or []
        parts.append(
            f"**{comp.get('id', '?')}** ({comp.get('domain', '')}): "
            f"caps={', '.join(str(c) for c in caps[:5]) or '—'}; "
            f"gaps={', '.join(str(g) for g in gaps[:5]) or '—'}"
        )
    text = "\n".join(p for p in parts if p.strip())
    return text[:max_chars]


def learnings_snippet(*, max_chars: int = 3500) -> str:
    blocks: list[str] = []
    used = 0
    for vault_path, body in read_business_notes("Learnings"):
        if "competitor" not in vault_path.lower():
            continue
        block = f"### `{vault_path}`\n{body[:1600]}\n"
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def combined_local_context(*, max_chars: int = 8000) -> str:
    parts = []
    intel = intel_context_snippet(max_chars=max_chars // 2)
    if intel:
        parts.append("### Structured intel (cache)\n" + intel)
    learn = learnings_snippet(max_chars=max_chars // 2)
    if learn:
        parts.append("### Prior Claude learnings\n" + learn)
    return "\n\n".join(parts)[:max_chars]


def build_intel_index_md(intel: dict[str, Any]) -> str:
    lines = [
        "# Competitor Intel Index",
        "",
        "Structured facts from `./run.sh competitor-scan` — used by **local model** paths when Claude is off.",
        "",
        f"- Updated: {intel.get('updated_at', '—')}",
        f"- Source: `{intel.get('source', '—')}`",
        "",
        "## Parity summary",
        "",
        str(intel.get("parity_summary") or "_(none)_"),
        "",
        "## Top gaps vs Filmnet",
        "",
    ]
    for gap in intel.get("top_gaps") or []:
        lines.append(f"- {gap}")
    if not intel.get("top_gaps"):
        lines.append("- _(none recorded)_")
    lines.extend(["", "## By competitor", ""])
    for comp in intel.get("competitors") or []:
        if not isinstance(comp, dict):
            continue
        lines.extend(
            [
                f"### {comp.get('name') or comp.get('id', '?')} (`{comp.get('domain', '')}`)",
                "",
                "**Capabilities (verified):**",
            ]
        )
        for cap in comp.get("capabilities") or []:
            lines.append(f"- {cap}")
        if not comp.get("capabilities"):
            lines.append("- _(none)_")
        lines.extend(["", "**Gaps vs Filmnet:**"])
        for g in comp.get("gaps_vs_filmnet") or []:
            lines.append(f"- {g}")
        if not comp.get("gaps_vs_filmnet"):
            lines.append("- _(none)_")
        sources = comp.get("sources") or []
        if sources:
            lines.extend(["", "**Sources:**"] + [f"- `{s}`" for s in sources[:6]])
        lines.append("")
    lines.extend(
        [
            "## When to use Claude again",
            "",
            "- Re-run `./run.sh competitor-scan` after major peer launches or quarterly refresh.",
            "- Feature bakes can still call Claude per-idea (`CLIO_COMPETITOR_ANALYSIS_CLAUDE`) — results land in `Learnings/competitor-*.md`.",
            "",
        ]
    )
    return "\n".join(lines)


def _live_fetch_block() -> str:
    cfg = load_competitor_config()
    blocks: list[str] = []
    for comp in cfg.get("seed_competitors") or []:
        if not isinstance(comp, dict) or comp.get("role") == "baseline":
            continue
        result = fetch_competitor_pages(comp)
        blocks.append(f"### Live: {comp.get('name')} ({comp.get('domain')})\n")
        for page in result.get("pages") or []:
            url = page.get("url") or ""
            blocks.append(f"**{url}**")
            if page.get("error"):
                blocks.append(f"_Fetch error: {page.get('error')}_")
            else:
                blocks.append(str(page.get("excerpt") or "")[:3000])
            blocks.append("")
    return "\n".join(blocks).strip()


def _clipping_block(*, max_chars: int = 12_000) -> str:
    blocks: list[str] = []
    used = 0
    for vault_path, body in read_business_notes("Competitors"):
        if vault_path.endswith("_discovered.md"):
            continue
        block = f"### `{vault_path}`\n{body[:2500]}\n"
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def _business_scan_block(*, max_chars: int = 6000) -> str:
    blocks: list[str] = []
    used = 0
    for rel in ("Filmnet-System-Map.md", "Filmnet-Business-Overview.md"):
        for vault_path, body in read_business_notes(""):
            if not vault_path.endswith(rel):
                continue
            block = f"### `{vault_path}`\n{body[:3000]}\n"
            if used + len(block) > max_chars:
                break
            blocks.append(block)
            used += len(block)
    return "\n".join(blocks)


def parse_vault_rebuild_output(raw: str) -> tuple[str, str, dict[str, Any]]:
    gap_m = _GAP.search(raw)
    rec_m = _REC.search(raw)
    json_m = _INTEL_JSON.search(raw)
    gap_md = gap_m.group(1).strip() if gap_m else raw.strip()
    rec_md = rec_m.group(1).strip() if rec_m else ""
    intel: dict[str, Any] = {}
    if json_m:
        blob = json_m.group(1).strip()
        try:
            intel = json.loads(blob)
        except json.JSONDecodeError:
            intel = {"parse_error": True, "raw": blob[:500]}
    return gap_md, rec_md, intel


def rebuild_vault_with_claude() -> dict[str, Any]:
    settings = get_settings()
    system = load_prompt("competitor-vault-rebuild-system.md")
    live = _live_fetch_block()
    clippings = _clipping_block()
    business = _business_scan_block()
    prompt = (
        "Rebuild competitor gap docs for Filmnet.\n\n"
        f"## Live public fetches\n{live or '_(fetch failed — use clippings)_'}\n\n"
        f"## Vault clippings\n{clippings or '_(none)_'}\n\n"
        f"## Filmnet business context (scans)\n{business or '_(none)_'}"
    )
    raw = run_claude(
        prompt,
        system_append=system,
        max_budget_usd=settings.clio_competitor_vault_budget_usd,
        timeout=settings.clio_competitor_vault_timeout_sec,
        usage_agent="business",
        usage_route="competitor_vault_claude",
    )
    gap_md, rec_md, intel_body = parse_vault_rebuild_output(raw)
    if not rec_md:
        rec_md = (
            "## Top recommendations (prioritized)\n\n"
            "_Regenerate — Claude response missing ---REC--- block._\n"
        )
    intel_payload: dict[str, Any] = {
        "source": "claude",
        "parity_summary": intel_body.get("parity_summary", ""),
        "top_gaps": intel_body.get("top_gaps") or [],
        "competitors": intel_body.get("competitors") or [],
        "verified_at": intel_body.get("verified_at") or datetime.now(timezone.utc).date().isoformat(),
    }
    save_intel(intel_payload)
    index_md = build_intel_index_md(intel_payload)
    index_row = write_business_note(
        INTEL_INDEX,
        index_md,
        title="Competitor Intel Index",
        topic="learnings",
        tags=["competitors", "intel", "local-model"],
        refresh_graphify=False,
    )
    return {
        "gap_md": gap_md,
        "rec_md": rec_md,
        "intel": intel_payload,
        "index": index_row,
        "source": "claude",
    }


def rebuild_vault_with_local() -> dict[str, Any]:
    """Local LLM or template using cached intel + clippings."""
    intel = load_intel()
    clippings = _clipping_block(max_chars=8000)
    combined = combined_local_context(max_chars=6000)

    if intel and intel.get("competitors"):
        from src.integrations.business_map_builder import _run_synth
        from src.integrations.query_synthesize import resolve_synthesize_backend

        backend = resolve_synthesize_backend()
        gap_md = _run_synth(
            f"Structured intel:\n{json.dumps(intel, ensure_ascii=False)[:8000]}\n\nClippings:\n{clippings[:6000]}",
            load_prompt("competitor-gap-synthesize.md"),
            backend=backend,
            route="competitor_gap_local",
            max_tokens=1200,
        )
        rec_md = _run_synth(
            f"Gap analysis:\n{gap_md[:6000]}\n\nIntel:\n{combined[:4000]}",
            load_prompt("competitor-recommendations-synthesize.md"),
            backend=backend,
            route="competitor_recommendations_local",
            max_tokens=900,
        )
        return {"gap_md": gap_md, "rec_md": rec_md, "intel": intel, "source": "local_llm"}

    if clippings:
        gap_md = "\n".join(
            [
                "## Summary",
                "",
                "_Local path — no structured intel cache. Run `./run.sh competitor-scan` with Claude enabled once._",
                "",
                "## Feature parity matrix",
                "",
                "| Capability | Filmnet | Peers | Notes |",
                "| --- | --- | --- | --- |",
                "| _(unsynthesized)_ | unknown | unknown | See clippings below |",
                "",
                "## Gaps — competitors have, we lack",
                "",
                "- Review clippings in `References/Business/Competitors/` manually or enable Claude vault rebuild.",
                "",
                clippings[:4000],
            ]
        )
        rec_md = (
            "## Top recommendations (prioritized)\n\n"
            "- Run `./run.sh competitor-scan` (default) to populate `data/cache/competitor_intel.json`.\n"
            "- Then set `CLIO_COMPETITOR_VAULT_CLAUDE=false` for local-only refreshes.\n"
        )
        return {"gap_md": gap_md, "rec_md": rec_md, "intel": {}, "source": "template"}

    raise RuntimeError("No competitor clippings — run competitor fetch first")


def synthesize_vault_docs(*, prefer_claude: bool | None = None) -> dict[str, Any]:
    settings = get_settings()
    use_claude = settings.clio_competitor_vault_claude if prefer_claude is None else prefer_claude
    if use_claude:
        try:
            return rebuild_vault_with_claude()
        except ClaudeCodeError:
            pass
    return rebuild_vault_with_local()


def local_competitor_analysis(idea: str, *, prd_draft: str = "", retrieval_context: str = "") -> str:
    """Feature-level competitor section without Claude."""
    from src.integrations.business_map_builder import _run_synth
    from src.integrations.gap_research_hints import competitor_corpus_snippet
    from src.integrations.query_synthesize import resolve_synthesize_backend

    combined = combined_local_context(max_chars=5000)
    vault = competitor_corpus_snippet(max_chars=3000)
    if not combined and not vault:
        return ""
    backend = resolve_synthesize_backend()
    prompt = (
        f"Feature idea:\n{idea.strip()}\n\n"
        f"PRD draft:\n{(prd_draft or '')[:4000]}\n\n"
        f"Structured intel + learnings:\n{combined or '_(none)_'}\n\n"
        f"Vault corpus:\n{vault or '_(none)_'}\n\n"
        f"Retrieval:\n{retrieval_context[:3000]}"
    )
    return _run_synth(
        prompt,
        load_prompt("competitor-analysis-system.md"),
        backend=backend,
        route="competitor_analysis_local",
        max_tokens=1100,
    )
