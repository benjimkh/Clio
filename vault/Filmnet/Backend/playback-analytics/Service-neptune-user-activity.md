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
  - "neptune/user-activity"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: playback-analytics
source_repo: clio
source_path: backend-vault-docs/playback-analytics/Service-neptune-user-activity.md
source_sha: cd736981a279dc2d3e48cc71f62b1003e6cb723a08a18cb7c92f2eb2821c03c2
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/user-activity
clio_mirror: false
---

# neptune/user-activity

**Domain:** User activity & analytics · **Topic:** [[playback-analytics/README|playback-analytics]]

## Filmnet role

User activity events for product analytics pipelines.

## Tier-1 scan

- Full scan: [[neptune-user-activity]]
- Deep analyze: `./run.sh backend-analyze neptune/user-activity`

- Branch: `develop` · commit `44bcfd1484fc`
- Languages: C#, JSON, YAML
- Deprecation signals: 0 

## Entrypoints

- `MigrateToNewStructure/Program.cs`
- `src/Presentation/Api/Program.cs`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
