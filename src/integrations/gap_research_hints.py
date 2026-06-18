"""Tier-1 gap-filling research hints — competitor, public web, business KB (0 LLM)."""

from __future__ import annotations

import re
from typing import Any

from src.config import vault_root_path
from src.integrations.business_vault import BUSINESS_PREFIX, read_business_notes
from src.integrations.competitor_research import load_competitor_config

_VERTICAL_MARKERS = re.compile(
    r"\b(?:shorts?|reels?|vertical|short[\s-]?form|swipe|feed|tiktok|instagram|youtube)\b",
    re.I,
)
_SOCIAL_MARKERS = re.compile(
    r"\b(?:comment(?:s|ing)?|like|dislike|share|social|engagement)\b",
    re.I,
)
_VOD_MARKERS = re.compile(
    r"\b(?:vod|stream(?:ing)?|episode|series|movie|film|watch)\b",
    re.I,
)

_KB_READ_PATHS = (
    "Learnings/Filmnet-Site-Intel-Index.md",
    "Learnings/Filmnet-Site-UX.md",
    "Learnings/Filmnet-Site-Business.md",
    "Competitor-Gap-Analysis.md",
    "Competitor-Recommendations.md",
    "Learnings/Competitor-Intel-Index.md",
    "Filmnet-Business-Overview.md",
    "Filmnet-System-Map.md",
    "README.md",
)


def _idea_tags(idea: str) -> set[str]:
    tags: set[str] = set()
    if _VERTICAL_MARKERS.search(idea):
        tags.update({"vertical", "short-form", "feed"})
    if _SOCIAL_MARKERS.search(idea):
        tags.add("social")
    if _VOD_MARKERS.search(idea):
        tags.add("vod")
    return tags


def _competitor_relevance(comp: dict[str, Any], tags: set[str]) -> tuple[int, str]:
    cid = str(comp.get("id") or "")
    name = str(comp.get("name") or cid)
    role = str(comp.get("role") or "competitor")
    score = 1 if role == "competitor" else 0
    reason = "general VOD peer"
    if "vertical" in tags or "short-form" in tags or "feed" in tags:
        if cid == "aparat":
            score += 4
            reason = "short-form / vertical video platform (closest regional peer)"
        elif cid in {"filimo", "namava"}:
            score += 2
            reason = "VOD apps — check for reels/shorts or vertical browse UX"
    if "social" in tags:
        if cid in {"filimo", "namava", "aparat"}:
            score += 1
            reason = "verify comments, likes, engagement on public pages"
    if cid == "filmnet":
        score = 0
        reason = "baseline — not a comparison target"
    return score, reason


def suggest_competitors(idea: str) -> list[dict[str, str]]:
    """Rank seed competitors for this feature idea."""
    tags = _idea_tags(idea)
    cfg = load_competitor_config()
    seeds = cfg.get("seed_competitors") or []
    ranked: list[tuple[int, dict[str, str]]] = []
    for comp in seeds:
        if not isinstance(comp, dict):
            continue
        cid = str(comp.get("id") or "")
        if cid == "filmnet":
            continue
        score, reason = _competitor_relevance(comp, tags)
        if score < 1:
            continue
        urls = comp.get("urls") or []
        ranked.append(
            (
                score,
                {
                    "id": cid,
                    "name": str(comp.get("name") or cid),
                    "domain": str(comp.get("domain") or ""),
                    "reason": reason,
                    "urls": ", ".join(str(u) for u in urls[:3]),
                },
            )
        )
    ranked.sort(key=lambda x: x[0], reverse=True)
    return [row for _, row in ranked]


def _vault_note_exists(relative: str) -> bool:
    return (vault_root_path() / BUSINESS_PREFIX / relative).is_file()


def competitor_corpus_snippet(*, max_chars: int = 4000) -> str:
    """Pull competitor gap docs + intel index + clipping intros into prompt context."""
    from src.integrations.competitor_intel import intel_context_snippet

    blocks: list[str] = []
    used = 0
    intel = intel_context_snippet(max_chars=max_chars // 3)
    if intel:
        blocks.append(f"### Intel cache\n{intel}\n")
        used += len(blocks[-1])
    priority_prefixes = ("Competitor", "Competitors/", "Learnings/Competitor")
    for vault_path, body in read_business_notes(""):
        if not any(marker in vault_path for marker in priority_prefixes):
            continue
        snippet = body[:1800]
        block = f"### `{vault_path}`\n{snippet}\n"
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n".join(blocks)


def build_gap_research_plan(idea: str) -> str:
    """
    Deterministic checklist for LLM + user — competitor scan, web research, KB gaps.
    """
    tags = _idea_tags(idea)
    competitors = suggest_competitors(idea)
    cfg = load_competitor_config()
    search_queries = [str(q) for q in (cfg.get("search_queries") or [])[:3]]

    lines = [
        "Use this checklist to propose **Gap-filling research** in the output.",
        "",
        "### Competitor comparison (Clio + manual)",
    ]
    if competitors:
        for c in competitors[:4]:
            lines.append(
                f"- **{c['name']}** (`{c['domain']}`) — {c['reason']}. "
                f"Public URLs: {c['urls'] or 'see config/competitors.yaml'}"
            )
    else:
        lines.append("- Run `./run.sh competitor-scan` to seed Filimo, Namava, Aparat, Telewebion clippings.")

    gap_ok = _vault_note_exists("Competitor-Gap-Analysis.md")
    rec_ok = _vault_note_exists("Competitor-Recommendations.md")
    if not gap_ok or not rec_ok:
        lines.append(
            "- **Action:** `./run.sh competitor-scan` — refreshes clippings and regenerates "
            "`Competitor-Gap-Analysis.md` + `Competitor-Recommendations.md`."
        )
    else:
        lines.append(
            "- Extend gap analysis for this feature: compare parity on "
            + ", ".join(sorted(tags) or {"core UX"})
            + " vs clippings in `References/Business/Competitors/`."
        )

    lines.extend(["", "### Public internet research (human or approved fetch)"])
    feature_queries = _web_research_queries(idea, tags)
    for q in feature_queries[:6]:
        lines.append(f"- Search / review: _{q}_")
    for q in search_queries:
        lines.append(f"- Market context (registry): _{q}_")

    lines.extend(["", "### Business KB — read or extend"])
    for rel in _KB_READ_PATHS:
        mark = "✓" if _vault_note_exists(rel) else "missing — run business-map / competitor-scan"
        lines.append(f"- `{BUSINESS_PREFIX}/{rel}` ({mark})")
    lines.append(
        f"- After research, add findings to `{BUSINESS_PREFIX}/Features/` or update gap docs; "
        "re-run Consult/Plan with the enriched vault."
    )
    return "\n".join(lines)


def _web_research_queries(idea: str, tags: set[str]) -> list[str]:
    queries: list[str] = []
    title = idea.strip()[:80]
    if "vertical" in tags or "short-form" in tags:
        queries.extend(
            [
                "Filimo vertical video or shorts feature Iran",
                "Namava mobile reels short content UX",
                "Aparat vertical video feed comments likes",
                "YouTube Shorts product requirements engagement features",
            ]
        )
    if "social" in tags:
        queries.append(f"{title} VOD comments likes moderation best practices")
    if "vod" in tags:
        queries.extend(
            [
                "Iran streaming platform episode list UX comparison",
                "SVOD short-form content monetization models",
            ]
        )
    if not queries:
        queries.append(f"Iran VOD competitors feature parity {title[:40]}")
    return queries


def format_gap_closing_actions(idea: str) -> str:
    """
    Deterministic appendix — maps common PRD gaps to competitor, web, and KB actions.
    Always appended to feature bake output so gaps come with next steps.
    """
    competitors = suggest_competitors(idea)
    comp_line = ", ".join(f"**{c['name']}**" for c in competitors[:3]) or "**Filimo**, **Namava**, **Aparat**"
    tags = _idea_tags(idea)
    ux_queries = _web_research_queries(idea, tags)[:3]

    lines = [
        "## Suggested actions to close gaps",
        "",
        "The items below address typical holes when the vault does not yet specify them. "
        "Always compare against **current Filmnet.ir UX** (Camila, Indra, KMP) — Filmnet does "
        "not ship this feature today; peers inspire **specific gaps**, not a full clone.",
        "",
        "### UX & content strategy",
        f"- **Filmnet baseline audit:** document today's browse/play paths on filmnet.ir and mobile "
        f"(home, detail, continue watching) vs desired Shorts/vertical behaviour — cite "
        f"`{BUSINESS_PREFIX}/../Filmnet-KB/product-KB/product-surfaces.md`.",
        f"- **Competitive UX teardown** on {comp_line} for **viewer patterns only** (vertical feed, "
        "gestures, clip rail) — not creator/upload flows.",
        "- **Content strategy:** editorial Shorts in CMS/catalog (trailers, clips, licensed shorts); "
        "max duration; moderation of published catalog — not user uploads.",
    ]
    if ux_queries:
        lines.append(
            "- **Public internet research**: "
            + " · ".join(f"_{q}_" for q in ux_queries[:3])
        )
    lines.extend(
        [
            f"- **Business KB**: extend the feature PRD under `{BUSINESS_PREFIX}/Features/` with a "
            f"UX & content section; cross-link `{BUSINESS_PREFIX}/Competitor-Gap-Analysis.md`.",
            "",
            "### Monetization & business model",
            f"- Read `{BUSINESS_PREFIX}/Filmnet-Business-Overview.md` and Filmnet-KB entitlement/revenue docs.",
            "- Compare peer monetization (ads-in-feed, premium-only Shorts, freemium teasers) via "
            "`./run.sh competitor-scan` and manual app review.",
            "- **Public internet research**: _Iran SVOD short-form monetization models_ · "
            "_YouTube Shorts / Reels monetization product summary_.",
            f"- **Business KB**: add a monetization options table (2–3 scenarios, pros/cons) — product sign-off required.",
            "",
            "### Timeline & resource allocation",
            f"- Use **acceptance criteria** above; size with eng leads per repo in `{BUSINESS_PREFIX}/Filmnet-System-Map.md`.",
            "- **Discovery sprint (1–2 weeks)**: UX teardown + `./run.sh competitor-scan` + sized backlog.",
            "- **MVP build:** vertical **watch** feed + reuse existing player/entitlement on Camila/KMP first; "
            "CMS/catalog type for editorial Shorts; phase comments/likes if needed.",
            f"- **Business KB**: record phased roadmap and owners in `{BUSINESS_PREFIX}/Features/`; use **Plan** tab to save.",
            "",
            build_gap_research_plan(idea).replace(
                "Use this checklist to propose **Gap-filling research** in the output.",
                "### Research runbook (competitor · web · KB)",
            ),
        ]
    )
    return "\n".join(lines)
