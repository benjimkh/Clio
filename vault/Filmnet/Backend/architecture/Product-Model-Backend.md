---
tags:
  - filmnet
  - backend
  - architecture
categories:
  - teams
  - backend
  - architecture
aliases:
  - "Backend product model"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Product-Model-Backend.md
source_sha: 48556f3cc600be6392545d65afb6b151b7d71cfd83b4fbb2167f11f303b158b2
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Backend & Filmnet product model

How **backend services** support Filmnet.ir and client apps (Camila, Indra, KMP, Carla). Tier-1 only — validate with owners before changing entitlement or payment flows.

### Filmnet product model (non-negotiable)
- Filmnet (`https://filmnet.ir`) is an **Iranian SVOD/AVOD streaming platform**. Users **watch** licensed/catalog content.
- Users do **not** record, upload, or edit video in Filmnet apps unless the brief **explicitly** requests UGC/creator tools.
- **YouTube Shorts / Instagram Reels / TikTok / Aparat** are **reference apps for specific UX patterns** (vertical feed, swipe, likes, comments) — **not** a product to clone wholesale and **not** a creator/upload model.
- Short-form on Filmnet is **editorial / CMS / catalog** content (trailers, clips, marketing, licensed shorts) ingested like other titles — not end-user uploads.
- Every feature proposal must start from **what Filmnet already has today**, then describe the **delta** (net-new). Do not write requirements as if Shorts/Reels UX already exists on Filmnet.
- Viewer journeys only: **discover → play → engage (like/comment) → continue / episode list** — plus entitlement, catalog moderation, analytics.
- List **creator/upload/in-app editing** under **Out of scope (v1)** unless the user explicitly asked for UGC.

### Filmnet VOD journeys (consult must know)
- **Subscribe / rent:** packages, payment (`filmnet-vod/payment`), entitlement via `neptune/subscriptions` — users unlock catalog content.
- **Browse & discover:** Camila home, sliders/widgets, search, categories, genres, artist pages, content detail — **not** a social UGC feed by default.
- **Watch:** browser `video.js` (Camila), ExoPlayer (Indra/KMP), MP4 on Carla TV web; HLS/MP4, subtitles, VAST ads where configured.
- **Continue & library:** continue watching, bookmarks, history, profiles, devices — reuse these patterns when proposing new surfaces (e.g. Shorts rail).
- **Cinema online:** ticket purchase flow on web/app — separate from SVOD catalog.
- **Offline:** Android Indra download — mobile-only capability.
- **Admin/CMS:** Anil / Anouk / V2 admin publish catalog — editorial content, not user upload.
- **Clients in flight:** Filmnet-KMP replacing legacy iOS/Android paths — call out which surface owns a change.

## Backend vs clients

| Layer | Owns | Examples in this vault |
| --- | --- | --- |
| **Client apps** | UX, players, offline | [[Mobile/New/README]] (KMP) · Frontend repos |
| **Catalog & API** | Browse, detail, auth tokens | [[catalog-api/README]] · `scrat/scrat` |
| **Entitlement** | Packages, plans, discounts | [[subscriptions/README]] |
| **Streaming** | CDN, edge, ads (VAST) | [[streaming-cdn/README]] |
| **Playback state** | Continue watching, history | [[playback-analytics/README]] |
| **Integrations** | Push, exports, bots | [[integrations/README]] |

**CMS / editorial** content enters via admin surfaces (Anil, Anouk) — not in the 17-repo scan set.
