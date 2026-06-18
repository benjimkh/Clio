---
tags:
  - filmnet
  - backend
  - streaming-cdn
categories:
  - teams
  - backend
  - streaming-cdn
aliases:
  - "neptune/vast"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/Service-neptune-vast.md
source_sha: a067eb84047775c0f67595f7cc1699cad5f2d2d01d855e6c1540130d1d895008
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/vast
clio_mirror: false
---

# neptune/vast

**Domain:** Advertising (VAST) · **Topic:** [[streaming-cdn/README|streaming-cdn]]

## Filmnet role

VAST ad decisioning and insertion for AVOD surfaces.

## Tier-1 scan

- Full scan: [[neptune-vast]]
- Deep analyze: `./run.sh backend-analyze neptune/vast`

- Branch: `develop` · commit `7cb22e8939c5`
- Languages: C#, JSON, YAML
- Deprecation signals: 0 

## Entrypoints

- `src/Presentation/Vast.Worker/Program.cs`
- `src/Presentation/Vast.Api.Internal/Program.cs`
- `src/Presentation/Vast.Api.Public/Program.cs`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
