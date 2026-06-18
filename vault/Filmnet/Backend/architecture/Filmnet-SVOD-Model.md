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
  - "Filmnet SVOD model"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Filmnet-SVOD-Model.md
source_sha: db171c0da31e677f1f368354ead69c6b15fb2d78ee3f271d6030b94b2d9225cb
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Filmnet SVOD business model (backend view)

### Filmnet product model (non-negotiable)
- Filmnet (`https://filmnet.ir`) is an **Iranian SVOD/AVOD streaming platform**. Users **watch** licensed/catalog content.
- Users do **not** record, upload, or edit video in Filmnet apps unless the brief **explicitly** requests UGC/creator tools.
- **YouTube Shorts / Instagram Reels / TikTok / Aparat** are **reference apps for specific UX patterns** (vertical feed, swipe, likes, comments) — **not** a product to clone wholesale and **not** a creator/upload model.
- Short-form on Filmnet is **editorial / CMS / catalog** content (trailers, clips, marketing, licensed shorts) ingested like other titles — not end-user uploads.
- Every feature proposal must start from **what Filmnet already has today**, then describe the **delta** (net-new). Do not write requirements as if Shorts/Reels UX already exists on Filmnet.
- Viewer journeys only: **discover → play → engage (like/comment) → continue / episode list** — plus entitlement, catalog moderation, analytics.
- List **creator/upload/in-app editing** under **Out of scope (v1)** unless the user explicitly asked for UGC.

### Current Filmnet UX baseline (filmnet.ir — today)
Filmnet **does not** ship a YouTube Shorts / Instagram Reels vertical creator or swipe-only feed today. Anchor proposals on existing surfaces:

| Surface | Where | What users do today |
| --- | --- | --- |
| **Camila** (web) | `https://filmnet.ir` | Home, search, content detail, categories, continue watching, bookmarks, packages, cinema online, browser playback (`video.js`), profiles |
| **Carla** (TV web) | `tv.filmnet.ir` | Simpler TV web; MP4 playback |
| **Indra** | Android / Android TV | Mobile + leanback TV apps; offline, notifications, ExoPlayer |
| **Filmnet-KMP** | iOS (+ planned cross-platform) | Rewrite path for mobile/TV clients |
| **Admin** | Anil / Anouk / V2 admin | Content publishing, entitlement, ops — **catalog** enters here, not user upload |

Shorts (or similar) would be a **new catalog + player + browse pattern** on these surfaces — not an assumption that Filmnet already works like YouTube.

### Filmnet VOD journeys (consult must know)
- **Subscribe / rent:** packages, payment (`filmnet-vod/payment`), entitlement via `neptune/subscriptions` — users unlock catalog content.
- **Browse & discover:** Camila home, sliders/widgets, search, categories, genres, artist pages, content detail — **not** a social UGC feed by default.
- **Watch:** browser `video.js` (Camila), ExoPlayer (Indra/KMP), MP4 on Carla TV web; HLS/MP4, subtitles, VAST ads where configured.
- **Continue & library:** continue watching, bookmarks, history, profiles, devices — reuse these patterns when proposing new surfaces (e.g. Shorts rail).
- **Cinema online:** ticket purchase flow on web/app — separate from SVOD catalog.
- **Offline:** Android Indra download — mobile-only capability.
- **Admin/CMS:** Anil / Anouk / V2 admin publish catalog — editorial content, not user upload.
- **Clients in flight:** Filmnet-KMP replacing legacy iOS/Android paths — call out which surface owns a change.

## What backend does *not* own

- **Editorial CMS** (Anil, Anouk, V2 admin) — publishes catalog; scrat serves it.
- **Client UX** — [[Mobile/New/README]] · Frontend repos.
- **UGC / creator upload** — out of scope unless explicitly requested.

## Revenue paths (backend)

| Path | Primary repos |
| --- | --- |
| SVOD packages | [[Service-neptune-subscriptions]] · [[Service-filmnet-vod-payment]] |
| Rent / TVOD | payment + scrat |
| Cinema online | scrat + subscriptions |
| AVOD + ads | [[Service-neptune-vast]] |
