---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "product-surfaces"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/product-surfaces.md
source_sha: 050ae8ecc4f4e3017370d1d6bca210c3684bee54413fd7eb814488f6e6d5ce68
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Product Surfaces

## User-Facing Clients

| Product Surface | Code Name / Repo | Primary Role | Notes |
|---|---|---|---|
| Website | Camila / `scrat/camila` | Full FilmNet web experience for desktop, laptop, and mobile browser | Main website at `https://filmnet.ir`; full search, profile, packages, cinema online, browser playback |
| TV Website | Carla / `scrat/carla` | Simple TV-oriented web experience | Active at `tv.filmnet.ir`; MP4-only production playback for older TV compatibility |
| Android App | `scrat/indra` | Mobile/tablet app | Offline viewing, notifications, in-app update, ExoPlayer playback |
| Android TV App | `scrat/indra` | Native TV/Android box app | Leanback TV experience, TV launcher/channel integration, ExoPlayer playback |
| iOS App | `github/benjimkh/Filmnet-KMP` | iOS rewrite path | Legacy iOS exists; KMP/SwiftUI rewrite is near-finished and intended to replace legacy iOS |
| KMP App Targets | `github/benjimkh/Filmnet-KMP` | Planned cross-platform replacement | Android mobile, Android TV, iOS, plus candidate tvOS/web targets |
| Campaign Landing | `filmnet-v2/custom-landing` | Campaign/festival registration | OTP-based flow; lifecycle and backend owner need validation |
| Bale Bot | `filmnet-vod/filmnet-bot` | Bale bot entry/contact capture | Production role needs validation |

## Admin And Backoffice Surfaces

| Surface | Repo | Product Role | Status |
|---|---|---|---|
| Anil | `scrat/anil` | Older admin panel over Scrat internal APIs | Still active for content team and call center |
| Anouk | `neptune/anouk` | Newer admin panel through backoffice gateway | Active transition surface |
| V2 Admin Panel | `filmnet-v2/filmnet-admin-panel` | Fresh unified admin panel | Under development, intended to replace Anil and Anouk |
| Admin Panel Placeholder | `filmnet-vod/admin-panel` | Under-development admin repo | Scanned branch had only default README |
| IP Locator Panel Placeholder | `filmnet-vod/iplocator-panel` | Under-development IP locator panel | Scanned branch had only default README |

## Important Client Product Facts

- Camila is the full web product and supports browser playback through
  `video.js`.
- Carla is intentionally simpler than Camila and production playback is MP4-only
  for older TV compatibility.
- Android mobile supports offline viewing, notifications, and in-app update.
- Android/Android TV releases are manually exported and uploaded to stores and
  the website.
- Active/reported Android distribution channels include Cafe Bazaar, Myket,
  Huma/Homa, gPlus, SamElectronic, Huawei, and Netbox.
- KMP is intended to become the replacement path for Android mobile, Android TV,
  and iOS, but migration and release ownership still need validation.

## Product Surface Questions To Ask In Specs

- Which client surfaces are affected?
- Is the change web-only, mobile-only, TV-only, admin-only, or cross-client?
- Which platform behavior is the source of truth if clients differ?
- Does the change affect playback, entitlement, payment, content publishing,
  profile/auth, analytics, notifications, or support?
- Does this require store release, web deploy, backend deploy, data migration,
  or admin training?
