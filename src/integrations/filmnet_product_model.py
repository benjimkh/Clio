"""Filmnet product model constraints for consult / feature bake (0 LLM)."""

from __future__ import annotations

import re
from pathlib import Path

from src.config import vault_root_path

# Non-negotiable — Filmnet is a licensed streaming catalog, not a UGC social network.
FILMNET_VIEWER_MODEL = """### Filmnet product model (non-negotiable)
- Filmnet (`https://filmnet.ir`) is an **Iranian SVOD/AVOD streaming platform**. Users **watch** licensed/catalog content.
- Users do **not** record, upload, or edit video in Filmnet apps unless the brief **explicitly** requests UGC/creator tools.
- **YouTube Shorts / Instagram Reels / TikTok / Aparat** are **reference apps for specific UX patterns** (vertical feed, swipe, likes, comments) — **not** a product to clone wholesale and **not** a creator/upload model.
- Short-form on Filmnet is **editorial / CMS / catalog** content (trailers, clips, marketing, licensed shorts) ingested like other titles — not end-user uploads.
- Every feature proposal must start from **what Filmnet already has today**, then describe the **delta** (net-new). Do not write requirements as if Shorts/Reels UX already exists on Filmnet.
- Viewer journeys only: **discover → play → engage (like/comment) → continue / episode list** — plus entitlement, catalog moderation, analytics.
- List **creator/upload/in-app editing** under **Out of scope (v1)** unless the user explicitly asked for UGC."""

_BASELINE_PATHS = (
    "References/Filmnet-KB/product-KB/product-surfaces.md",
    "References/Filmnet-KB/knowledge/systems/client-applications.md",
)

_CONSULT_EXTRA_PATHS = (
    "References/Filmnet-KB/knowledge/systems/architecture.md",
)

# Tier-1 VOD journeys — always available even if vault paths are missing.
FILMNET_VOD_JOURNEYS = """### Filmnet VOD journeys (consult must know)
- **Subscribe / rent:** packages, payment (`filmnet-vod/payment`), entitlement via `neptune/subscriptions` — users unlock catalog content.
- **Browse & discover:** Camila home, sliders/widgets, search, categories, genres, artist pages, content detail — **not** a social UGC feed by default.
- **Watch:** browser `video.js` (Camila), ExoPlayer (Indra/KMP), MP4 on Carla TV web; HLS/MP4, subtitles, VAST ads where configured.
- **Continue & library:** continue watching, bookmarks, history, profiles, devices — reuse these patterns when proposing new surfaces (e.g. Shorts rail).
- **Cinema online:** ticket purchase flow on web/app — separate from SVOD catalog.
- **Offline:** Android Indra download — mobile-only capability.
- **Admin/CMS:** Anil / Anouk / V2 admin publish catalog — editorial content, not user upload.
- **Clients in flight:** Filmnet-KMP replacing legacy iOS/Android paths — call out which surface owns a change."""

FILMNET_UX_BASELINE_FALLBACK = """### Current Filmnet UX baseline (filmnet.ir — today)
Filmnet **does not** ship a YouTube Shorts / Instagram Reels vertical creator or swipe-only feed today. Anchor proposals on existing surfaces:

| Surface | Where | What users do today |
| --- | --- | --- |
| **Camila** (web) | `https://filmnet.ir` | Home, search, content detail, categories, continue watching, bookmarks, packages, cinema online, browser playback (`video.js`), profiles |
| **Carla** (TV web) | `tv.filmnet.ir` | Simpler TV web; MP4 playback |
| **Indra** | Android / Android TV | Mobile + leanback TV apps; offline, notifications, ExoPlayer |
| **Filmnet-KMP** | iOS (+ planned cross-platform) | Rewrite path for mobile/TV clients |
| **Admin** | Anil / Anouk / V2 admin | Content publishing, entitlement, ops — **catalog** enters here, not user upload |

Shorts (or similar) would be a **new catalog + player + browse pattern** on these surfaces — not an assumption that Filmnet already works like YouTube."""

_PEER_UX_REFERENCE = re.compile(
    r"\b(?:youtube|instagram|reels?|tiktok|aparat|like what we have in|similar to)\b",
    re.I,
)
_UGC_EXPLICIT = re.compile(
    r"\b(?:ugc|user[\s-]?generated|creator(?:s| tools)?|upload(?:ing)?|record(?:ing)?|"
    r"shoot(?:ing)?|in-app (?:camera|editor)|users? (?:create|make|produce|film))\b",
    re.I,
)
_UGC_DRIFT = re.compile(
    r"\b(?:users?\s+(?:can|will|may)\s+(?:create|record|upload|edit|publish)|"
    r"video creation and editing|basic (?:video )?creation|creator tools|"
    r"create a Shorts video|create and edit|from the home screen or by tapping [\"']?create)\b",
    re.I,
)
_ASSUMES_EXISTING_SHORTS = re.compile(
    r"\b(?:existing Shorts|Shorts feature will integrate|already supports Shorts|"
    r"users will create|tap [\"']?create[\"']?)\b",
    re.I,
)


def _read_vault_excerpt(relative: str, *, max_chars: int = 2200) -> str:
    path = vault_root_path() / relative
    if not path.is_file():
        return ""
    try:
        body = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    if body.startswith("---"):
        end = body.find("\n---", 3)
        if end != -1:
            body = body[end + 4 :].lstrip()
    return body[:max_chars].strip()


def filmnet_ux_baseline_snippet(*, max_chars: int = 4500) -> str:
    """Tier-1 Filmnet.ir baseline — prefers site crawl cache, then Filmnet-KB excerpts."""
    from src.integrations.filmnet_site_intel import has_site_intel, site_context_snippet

    blocks: list[str] = []
    used = 0
    if has_site_intel():
        site = site_context_snippet(max_chars=min(max_chars // 2 + 500, max_chars))
        if site.strip():
            blocks.append("### Filmnet.ir documented baseline (Clio site scan)\n" + site)
            used += len(blocks[-1])
    if used < max_chars:
        blocks.append(FILMNET_UX_BASELINE_FALLBACK)
        used += len(blocks[-1])
    if used < max_chars:
        blocks.append(FILMNET_VOD_JOURNEYS)
        used += len(blocks[-1])
    for rel in _BASELINE_PATHS:
        if used >= max_chars:
            break
        excerpt = _read_vault_excerpt(rel, max_chars=2000)
        if not excerpt:
            continue
        block = f"### Vault: `{rel}`\n{excerpt}\n"
        if used + len(block) > max_chars:
            break
        blocks.append(block)
        used += len(block)
    return "\n\n".join(blocks)[:max_chars]


def filmnet_consult_knowledge_block(*, max_chars: int = 6500) -> str:
    """
    Mandatory Filmnet.ir / VOD product context for business consult synthesis.
    Combines product model barricades, UX baseline, and extra architecture excerpt.
    """
    parts = [
        FILMNET_VIEWER_MODEL,
        filmnet_ux_baseline_snippet(max_chars=min(4800, max_chars - 800)),
    ]
    used = sum(len(p) for p in parts)
    for rel in _CONSULT_EXTRA_PATHS:
        excerpt = _read_vault_excerpt(rel, max_chars=1600)
        if not excerpt:
            continue
        block = f"### Vault: `{rel}`\n{excerpt}\n"
        if used + len(block) > max_chars:
            break
        parts.append(block)
        used += len(block)
    return "\n\n".join(parts)


def enrich_feature_idea_for_synth(idea: str) -> str:
    """Clarify peer-app references and require Filmnet baseline-first thinking."""
    text = (idea or "").strip()
    if not text:
        return text
    lines = [text]
    if _PEER_UX_REFERENCE.search(text) and not _UGC_EXPLICIT.search(text):
        lines.append(
            "**Interpretation (Filmnet product model):** YouTube Shorts / Instagram Reels / similar "
            "names mean the **viewer experience** Filmnet should move toward (vertical short-form "
            "**watching**, likes, comments, clip lists) — **not** user-created uploads and **not** "
            "assuming Filmnet already has that UX on filmnet.ir today."
        )
    lines.append(
        "**Required framing:** Start from **current Filmnet.ir / app UX** (Camila, Indra, KMP, Carla), "
        "state honestly what is **missing today**, then define the **delta** for this feature."
    )
    return "\n\n".join(lines)


def ugc_drift_warning(idea: str, baked: str) -> str:
    """Prepend a correction callout when synth output wrongly assumes UGC or existing Shorts UX."""
    if _UGC_EXPLICIT.search(idea or ""):
        return baked
    body = baked or ""
    if not _UGC_DRIFT.search(body) and not _ASSUMES_EXISTING_SHORTS.search(body):
        return baked
    callout = (
        "> **Filmnet UX correction:** Filmnet today is catalog + player on **filmnet.ir / mobile / TV** "
        "(home, detail pages, continue watching — **no** Shorts/Reels vertical feed yet). Users **watch** "
        "editorial Shorts from catalog/CMS — they do not create or edit in-app. YouTube/Reels are **pattern "
        "references** only. Reframe requirements as **delta from current Filmnet UX** + reuse of player, "
        "entitlement, comments/likes where context supports them.\n\n"
    )
    return callout + baked
