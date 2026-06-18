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
  - "product-domain-map"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: product-KB/domains/product-domain-map.md
source_sha: 61f6dc1bf287baeef1ec2970ced3ec28136395f047637ca8ff7c2a4ed0d00184
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Product Domain Map

## Domain Summary

| Product Domain | Primary Systems | Product Meaning | Key Risk |
|---|---|---|---|
| Core client API | `scrat/scrat` | Main backend used by clients | Broad client impact |
| Catalog/content metadata | `scrat/scrat`, Anil | Content pages, taxonomy, widgets, metadata | Bad metadata or wrong linkage affects discovery/playback |
| Content publishing/transcode | Anil, Anouk, `neptune/cdn-manager` | From content metadata and file upload to playable video | Manual workflow, wrong file linkage, transcode failure |
| Playback URL/auth | `scrat/scrat`, `neptune/cdn-manager` | User playback access and URL generation | Playback outage or unauthorized access |
| Streaming/CDN | CDN Manager, Edge Manager, edge monitoring, CDN infra | Delivery routing and playback performance | Production playback incidents |
| Subscription/entitlement | `neptune/subscriptions`, Scrat | Whether users can access paid content | Revenue and access correctness |
| Payment/provider callbacks | `filmnet-vod/payment`, `neptune/subscriptions` | Payment confirmation, callbacks, provider flows | Revenue loss, double charge, failed entitlement |
| Cinema online | Scrat, subscriptions, payment | Ticket purchase and access | Payment and entitlement errors |
| VAST/advertising | `neptune/vast` | Ad campaigns and VAST/VMAP ad serving | Commercial impact, playback/ad issues |
| User activity | `neptune/user-activity` | Bookmarks, ratings, comments | UX and moderation quality |
| Watch/resume/history | `filmnet-vod/watchstat` | Continue watching, watch history, resume | Trust and retention impact |
| Notifications/SMS | `neptune/notification-management` | OTP/SMS/provider-based notification flows | Login/support/marketing failures |
| IP/ISP/access context | `filmnet-vod/iplocator` | ISP rules, geo/access restrictions, internet pricing | Wrong access/pricing behavior |
| Third-party data export | `filmnet-vod/thirdpartydataservice` | Partner/catalog exports and signed CDN URLs | Partner breakage and external security |
| Recommendation | `scrat/recommendation-system` | Similar-content recommendations | Discovery quality |
| Product analytics | InTrack, Metrix, Firebase, backend events | Usage and customer/product measurement | Bad decision data |
| Admin/RBAC | Anil, Anouk, V2 Admin, backoffice gateway | Admin access and operations | Privileged action risk |
| Manual bulk operations | `filmnet-vod/bulkactions` | Manual production catalog/CDN changes | High-risk irreversible production changes |

## Critical Product Dependencies

- All major clients depend on `scrat/scrat` public APIs.
- Scrat depends on subscription, payment, CDN Manager, VAST, user activity,
  WatchStat, and IP locator domains.
- Content publishing depends on both admin panels today: metadata in Anil and
  video-file/transcode operations in Anouk.
- Payment and subscription behavior spans multiple systems and is owned by
  Kamran Abdi plus the backend team.
- CDN Manager and transcoder-related backend work are owned by Mohammad CDN.
- DevOps owns edge/origin/server-group operational changes.

## Product Impact Rules

Treat a change as high risk if it touches any of these:

- payment, subscription, voucher, discount, entitlement, or store purchase
- playback URL generation, CDN routing, edge selection, transcode, subtitles, or
  audio tracks
- admin RBAC, privileged admin operations, manual top-up, KYC, or settlement
  redrive
- content publishing, final file linkage, third-party data export, or signed
  playback URLs
- watch history, continue watching, or analytics pipelines used by marketing
- source-code secrets, credentials, or production configuration
