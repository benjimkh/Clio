---
tags:
  - filmnet
  - backend
  - playback-analytics
categories:
  - teams
  - backend
  - playback-analytics
aliases:
  - "filmnet-vod/watchstat"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: playback-analytics
source_repo: clio
source_path: backend-vault-docs/playback-analytics/Service-filmnet-vod-watchstat.md
source_sha: c035022f03a13c53e2dd6962e1ede362848ba78e62d91a0fde7735d630ee141e
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/watchstat
clio_mirror: false
---

# filmnet-vod/watchstat

**Domain:** Watch history & resume · **Topic:** [[playback-analytics/README|playback-analytics]]

## Filmnet role

Watch history and **continue watching** state for apps and web.

## Tier-1 scan

- Full scan: [[filmnet-vod-watchstat]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/watchstat`

- Branch: `develop` · commit `3d066c9f5af0`
- Languages: C#, JSON, YAML
- Deprecation signals: 0 

## Entrypoints

- `Filmnet.VOD.WatchStat.Test/Program.cs`
- `Filmnet.VOD.FileManager.Api/Program.cs`
- `Filmnet.VOD.WatchStat.Api/Program.cs`

## Related services

- `filmnet-vod/payment` → [[Service-filmnet-vod-payment]]
- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
