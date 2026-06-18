---
tags:
  - filmnet
  - business
  - business
  - map
categories:
  - references
  - business
aliases:
  - "Filmnet Business Overview"
created: 2026-06-18
cssclasses:
  - clio-native
  - business-intel
topic: business
source_repo: clio
synced_at: 2026-06-18T10:17:30+00:00
clio_mirror: false
---

# Filmnet Business Overview

Revenue, entitlement, and streaming domains — inferred from backend scan notes only.

## Backend scope

Seventeen scratnet backend repos under `Develop/backend/` (branch per `config/backend_repos.yaml`).

| Repo | Group | Vault scan |
| --- | --- | --- |
| `filmnet-vod/edge-monitoring` | filmnet-vod | `References/Business/Codebase/filmnet-vod-edge-monitoring.md` |
| `filmnet-vod/filmnet-bot` | filmnet-vod | `References/Business/Codebase/filmnet-vod-filmnet-bot.md` |
| `filmnet-vod/filmnet.vod.subscription` | filmnet-vod | `References/Business/Codebase/filmnet-vod-filmnet-vod-subscription.md` |
| `filmnet-vod/filmnetvodtools` | filmnet-vod | `References/Business/Codebase/filmnet-vod-filmnetvodtools.md` |
| `filmnet-vod/iplocator` | filmnet-vod | `References/Business/Codebase/filmnet-vod-iplocator.md` |
| `filmnet-vod/payment` | filmnet-vod | `References/Business/Codebase/filmnet-vod-payment.md` |
| `filmnet-vod/thirdpartydataservice` | filmnet-vod | `References/Business/Codebase/filmnet-vod-thirdpartydataservice.md` |
| `filmnet-vod/watchstat` | filmnet-vod | `References/Business/Codebase/filmnet-vod-watchstat.md` |
| `neptune/cdn-manager` | neptune | `References/Business/Codebase/neptune-cdn-manager.md` |
| `neptune/edge-manager` | neptune | `References/Business/Codebase/neptune-edge-manager.md` |
| `neptune/notification-management` | neptune | `References/Business/Codebase/neptune-notification-management.md` |
| `neptune/precache-manager` | neptune | `References/Business/Codebase/neptune-precache-manager.md` |
| `neptune/subscriptions` | neptune | `References/Business/Codebase/neptune-subscriptions.md` |
| `neptune/user-activity` | neptune | `References/Business/Codebase/neptune-user-activity.md` |
| `neptune/vast` | neptune | `References/Business/Codebase/neptune-vast.md` |
| `scrat/recommendation-system` | scrat | `References/Business/Codebase/scrat-recommendation-system.md` |
| `scrat/scrat` | scrat | `References/Business/Codebase/scrat-scrat.md` |

## Revenue & entitlement (scan-inferred)

Repos touching subscription/payment (from scan paths + cross-refs only):

- `neptune/subscriptions` — entrypoints: `src/Presentation/Subscription.Api.Internal/Program.cs`, `src/Presentation/Subscription.Web/Program.cs`, `src/Presentation/Subscription.Api/Program.cs`; refs: `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`
- `filmnet-vod/filmnet.vod.subscription` — entrypoints: `src/Presentation/Api/Program.cs`; refs: `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`
- `scrat/scrat` — entrypoints: `toys/ElasticImportTest/Program.cs`, `toys/ImdbCrawlerComsumer.Test/Program.cs`, `CopyElastic/Program.cs`; refs: `filmnet-vod/payment`, `filmnet-vod/watchstat`, `neptune/cdn-manager`, `neptune/edge-manager`
- `neptune/cdn-manager` — entrypoints: `Worker.TranscodedJournalVideo/Program.cs`, `VideoFilesInfo/Program.cs`, `Internal.Api/Program.cs`; refs: `filmnet-vod/iplocator`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `filmnet-vod/filmnetvodtools` — entrypoints: `FilmnetVisitMessage/Program.cs`, `VoucherCodeGenerator/Program.cs`, `MigrateWatchDataToRedis/Program.cs`; refs: `filmnet-vod/watchstat`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`
- `filmnet-vod/payment` — entrypoints: `Filmnet.VOD.Payment.Api/Program.cs`, `Filmnet.VOD.Payment.Worker.Withdrawer/Program.cs`, `Filmnet.VOD.Payment.Tara.Web/Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `neptune/notification-management` — entrypoints: `src/Presentation/Api/Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/precache-manager`, `neptune/subscriptions`
- `filmnet-vod/thirdpartydataservice` — entrypoints: `ThirdPartyDataService/Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `neptune/user-activity` — entrypoints: `MigrateToNewStructure/Program.cs`, `src/Presentation/Api/Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `neptune/vast` — entrypoints: `src/Presentation/Vast.Worker/Program.cs`, `src/Presentation/Vast.Api.Internal/Program.cs`, `src/Presentation/Vast.Api.Public/Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `filmnet-vod/watchstat` — entrypoints: `Filmnet.VOD.WatchStat.Test/Program.cs`, `Filmnet.VOD.FileManager.Api/Program.cs`, `Filmnet.VOD.WatchStat.Api/Program.cs`; refs: `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`
- `filmnet-vod/edge-monitoring` — entrypoints: `Program.cs`; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`
- `neptune/edge-manager` — entrypoints: —; refs: `neptune/cdn-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/subscriptions`
- `neptune/precache-manager` — entrypoints: —; refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/subscriptions`

## Streaming & CDN (scan-inferred)

- `neptune/cdn-manager` — infra: —
- `filmnet-vod/edge-monitoring` — infra: —
- `neptune/edge-manager` — infra: —
- `neptune/precache-manager` — infra: —

## Ads / VAST (scan-inferred)

- `neptune/vast` — cross-refs: `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/subscriptions`, `neptune/user-activity`

## Legacy / deprecation hotspots

- `scrat/scrat` — **26** signals · see [[Deprecated-Services-Map]]
- `filmnet-vod/payment` — **8** signals · see [[Deprecated-Services-Map]]
- `neptune/cdn-manager` — **6** signals · see [[Deprecated-Services-Map]]
- `filmnet-vod/filmnetvodtools` — **3** signals · see [[Deprecated-Services-Map]]
- `neptune/notification-management` — **3** signals · see [[Deprecated-Services-Map]]

## Gaps (not in backend scan set)

- Client apps (Camila, Indra, KMP, Carla) — see [[Product-Model-Backend]] and [[Mobile/New/README]].
- CMS / Anil / Anouk — editorial admin; not all repos scanned yet.
- Run `./run.sh backend-clone` + `backend-scan` when on VPN for missing clones.
