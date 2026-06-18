---
tags:
  - filmnet
  - business
  - competitors
  - intel
  - local-model
categories:
  - references
  - business
aliases:
  - "Competitor Intel Index"
created: 2026-06-14
cssclasses:
  - clio-native
  - business-intel
topic: learnings
source_repo: clio
synced_at: 2026-06-14T19:23:25+00:00
clio_mirror: false
---

# Competitor Intel Index

Structured facts from `./run.sh competitor-scan` — used by **local model** paths when Claude is off.

- Updated: 2026-06-14T19:23:25+00:00
- Source: `claude`

## Parity summary

Based on sparse public fetch data (homepage taglines only) and vault clippings as of 2026-06-14, Filmnet's confirmed differentiators are exclusive Persian dubbing, a cinema-online section, an in-house recommendation system (scrat), VAST infrastructure for ad-supported playback, and live sports content. Filimo and Namava are confirmed subscription VOD peers but their full feature sets could not be verified from public pages alone. Aparat is confirmed as a UGC video subscription platform — a surface Filmnet does not address. Telewebion's domain failed to resolve. Most capability comparisons are marked unknown pending authenticated app research.

## Top gaps vs Filmnet

- UGC and user-uploaded video (Aparat leads; Filmnet curated-only)
- Live broadcast TV streaming (Telewebion assumed to lead; Filmnet has no confirmed live-TV layer)
- Offline/download playback (unconfirmed at all platforms — potential first-mover opportunity)
- Full Filimo and Namava feature surfaces (authenticated teardown needed)

## By competitor

### filimo (`filimo.com`)

**Capabilities (verified):**
- subscription_vod
- iranian_film_and_series_streaming

**Gaps vs Filmnet:**
- exclusive_persian_dubbing_unconfirmed
- vast_ad_tier_unconfirmed
- recommendation_engine_unconfirmed
- cinema_online_section_unconfirmed

**Sources:**
- `https://www.filimo.com/`
- `References/Business/Competitors/filimo.md`

### namava (`namava.ir`)

**Capabilities (verified):**
- subscription_vod_assumed

**Gaps vs Filmnet:**
- all_capabilities_unconfirmed

**Sources:**
- `https://www.namava.ir/`
- `References/Business/Competitors/namava.md`

### aparat (`aparat.com`)

**Capabilities (verified):**
- ugc_video_platform
- video_subscription_service

**Gaps vs Filmnet:**
- no_exclusive_dubbing_evidenced
- no_cinema_online_evidenced
- no_recommendation_engine_evidenced

**Sources:**
- `https://www.aparat.com/`
- `References/Business/Competitors/aparat.md`

### telewebion (`telewebion.com`)

**Capabilities (verified):**
- live_tv_streaming_assumed

**Gaps vs Filmnet:**
- all_capabilities_unconfirmed_fetch_failed

**Sources:**
- `References/Business/Competitors/telewebion.md`

## When to use Claude again

- Re-run `./run.sh competitor-scan` after major peer launches or quarterly refresh.
- Feature bakes can still call Claude per-idea (`CLIO_COMPETITOR_ANALYSIS_CLAUDE`) — results land in `Learnings/competitor-*.md`.
