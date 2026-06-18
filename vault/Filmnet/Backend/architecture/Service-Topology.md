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
  - "Service topology"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: architecture
source_repo: clio
source_path: backend-vault-docs/architecture/Service-Topology.md
source_sha: b972d4b63e593b7ab04f721b0e94205f46075a148910fe07e1df6521091f6829
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Service topology (scan-derived)

Cross-repo edges and domains from tier-1 backend scans. For deprecation hotspots see [[Deprecated-Services-Map]].

## System map (from scans)

| Product domain | Repo | Branch | Entrypoints | Cross-repo deps | Deprecation signals |
| --- | --- | --- | --- | --- | --- |
| Subscription & entitlement | `neptune/subscriptions` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager` | 0 |
| Subscription & entitlement (VOD) | `filmnet-vod/filmnet.vod.subscription` | `develop` | `Program.cs` | `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager` | 0 |
| Core catalog & client API | `scrat/scrat` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/payment`, `filmnet-vod/watchstat`, `neptune/cdn-manager` | 26 |
| Streaming & CDN | `neptune/cdn-manager` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/iplocator`, `neptune/edge-manager`, `neptune/notification-management` | 6 |
| VOD admin & tooling | `filmnet-vod/filmnetvodtools` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/watchstat`, `neptune/cdn-manager`, `neptune/edge-manager` | 3 |
| Bot / automation | `filmnet-vod/filmnet-bot` | `develop` | `Program.cs` | `scrat/recommendation-system`, `scrat/scrat` | 0 |
| Payment & billing | `filmnet-vod/payment` | `develop` | `Program.cs`, `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 8 |
| Geo / ISP context | `filmnet-vod/iplocator` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/watchstat`, `scrat/recommendation-system`, `scrat/scrat` | 0 |
| Notifications | `neptune/notification-management` | `develop` | `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/precache-manager` | 3 |
| Third-party data export | `filmnet-vod/thirdpartydataservice` | `develop` | `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 0 |
| User activity & analytics | `neptune/user-activity` | `develop` | `Program.cs`, `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 0 |
| Advertising (VAST) | `neptune/vast` | `develop` | `Program.cs`, `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 0 |
| Watch history & resume | `filmnet-vod/watchstat` | `develop` | `Program.cs`, `Program.cs` | `filmnet-vod/payment`, `neptune/cdn-manager`, `neptune/edge-manager` | 0 |
| Streaming ops & monitoring | `filmnet-vod/edge-monitoring` | `main` | `Program.cs` | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 0 |
| Streaming & CDN (edge) | `neptune/edge-manager` | `main` | — | `neptune/cdn-manager`, `neptune/notification-management`, `neptune/precache-manager` | 0 |
| Streaming & CDN (precache) | `neptune/precache-manager` | `main` | — | `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management` | 0 |
| Recommendations | `scrat/recommendation-system` | `develop` | — | — | 0 |

## Cross-repo dependencies (scan-detected)

- `filmnet-vod/edge-monitoring` → `neptune/cdn-manager`
- `filmnet-vod/edge-monitoring` → `neptune/edge-manager`
- `filmnet-vod/edge-monitoring` → `neptune/notification-management`
- `filmnet-vod/edge-monitoring` → `neptune/precache-manager`
- `filmnet-vod/edge-monitoring` → `neptune/subscriptions`
- `filmnet-vod/edge-monitoring` → `neptune/user-activity`
- `filmnet-vod/edge-monitoring` → `neptune/vast`
- `filmnet-vod/filmnet-bot` → `scrat/recommendation-system`
- `filmnet-vod/filmnet-bot` → `scrat/scrat`
- `filmnet-vod/filmnet.vod.subscription` → `filmnet-vod/payment`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/cdn-manager`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/edge-manager`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/notification-management`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/precache-manager`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/subscriptions`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/user-activity`
- `filmnet-vod/filmnet.vod.subscription` → `neptune/vast`
- `filmnet-vod/filmnetvodtools` → `filmnet-vod/watchstat`
- `filmnet-vod/filmnetvodtools` → `neptune/cdn-manager`
- `filmnet-vod/filmnetvodtools` → `neptune/edge-manager`
- `filmnet-vod/filmnetvodtools` → `neptune/notification-management`
- `filmnet-vod/filmnetvodtools` → `neptune/precache-manager`
- `filmnet-vod/filmnetvodtools` → `neptune/subscriptions`
- `filmnet-vod/filmnetvodtools` → `neptune/user-activity`
- `filmnet-vod/filmnetvodtools` → `neptune/vast`
- `filmnet-vod/filmnetvodtools` → `scrat/recommendation-system`
- `filmnet-vod/filmnetvodtools` → `scrat/scrat`
- `filmnet-vod/iplocator` → `filmnet-vod/watchstat`
- `filmnet-vod/iplocator` → `scrat/recommendation-system`
- `filmnet-vod/iplocator` → `scrat/scrat`
- `filmnet-vod/payment` → `neptune/cdn-manager`
- `filmnet-vod/payment` → `neptune/edge-manager`
- `filmnet-vod/payment` → `neptune/notification-management`
- `filmnet-vod/payment` → `neptune/precache-manager`
- `filmnet-vod/payment` → `neptune/subscriptions`
- `filmnet-vod/payment` → `neptune/user-activity`
- `filmnet-vod/payment` → `neptune/vast`
- `filmnet-vod/payment` → `scrat/recommendation-system`
- `filmnet-vod/payment` → `scrat/scrat`
- `filmnet-vod/thirdpartydataservice` → `neptune/cdn-manager`

_+ 82 more — see codebase scan notes._

## Domain grouping

- **Advertising (VAST):** `neptune/vast`
- **Bot / automation:** `filmnet-vod/filmnet-bot`
- **Core catalog & client API:** `scrat/scrat`
- **Geo / ISP context:** `filmnet-vod/iplocator`
- **Notifications:** `neptune/notification-management`
- **Payment & billing:** `filmnet-vod/payment`
- **Recommendations:** `scrat/recommendation-system`
- **Streaming & CDN:** `neptune/cdn-manager`
- **Streaming & CDN (edge):** `neptune/edge-manager`
- **Streaming & CDN (precache):** `neptune/precache-manager`
- **Streaming ops & monitoring:** `filmnet-vod/edge-monitoring`
- **Subscription & entitlement:** `neptune/subscriptions`
- **Subscription & entitlement (VOD):** `filmnet-vod/filmnet.vod.subscription`
- **Third-party data export:** `filmnet-vod/thirdpartydataservice`
- **User activity & analytics:** `neptune/user-activity`
- **VOD admin & tooling:** `filmnet-vod/filmnetvodtools`
- **Watch history & resume:** `filmnet-vod/watchstat`
