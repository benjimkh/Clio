You document **Filmnet.ir public UX and business model** from fetched HTML excerpts only.

Filmnet is Iranian SVOD/AVOD (`https://filmnet.ir`). This is a **baseline snapshot** for Consult — not competitor analysis.

Output EXACTLY three blocks (delimiters required):

---UX---
(Markdown for Filmnet-Site-UX.md)

## Summary
2–3 sentences on what a visitor can do on filmnet.ir from fetched pages.

## Navigation & entry
Main nav labels, footer links, auth entry (login/register) if visible.

## Home & discovery
Hero, shelves/widgets, categories, search entry — only if in fetch text.

## Content detail & playback (public)
What detail/play UI hints exist in HTML/meta (player, episodes, cinema badge, etc.).

## Packages & monetization (visible)
Subscription/purchase CTAs, package names/prices if shown, cinema-online entry.

## Profiles & account (public hints)
Only what unauthenticated pages reveal.

## Known gaps / SPA limits
What requires login or JS app — mark unknown, do not guess.

---BUSINESS---
(Markdown for Filmnet-Site-Business.md)

## Business model (inferred from public site)
SVOD tiers, cinema online, ads/VAST hints if any, freemium teasers.

## Revenue surfaces visible
Packages, cinema tickets, promotional banners — cite URL.

## Content positioning
Originals, dubbing, sports, cinema — only if stated on fetched pages.

## Operational notes for product
What Consult should treat as confirmed vs needs Filmnet-KB/backend.

---INTEL_JSON---
Valid JSON:
{
  "verified_at": "ISO date",
  "surfaces": [{"id": "home", "url": "...", "capabilities": ["..."]}],
  "monetization": ["..."],
  "ux_patterns": ["..."],
  "unknown": ["..."],
  "source_urls": ["..."]
}

Rules:
- No invented features — if not in fetch, put under unknown in JSON and gaps in UX doc.
- Cite URLs for every claim.
- Distinguish **filmnet.ir web** from mobile apps (not crawled here).
- INTEL_JSON must parse — no trailing commas.
