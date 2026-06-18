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
  - "neptune/precache-manager"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/Service-neptune-precache-manager.md
source_sha: 2408c04e618b12418d2723e27fa767790f61e79786253722a7573da29bc7cc98
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/precache-manager
clio_mirror: false
---

# neptune/precache-manager

**Domain:** Streaming & CDN (precache) · **Topic:** [[streaming-cdn/README|streaming-cdn]]

## Filmnet role

Warm-cache / precache orchestration for popular assets.

## Tier-1 scan

- Full scan: [[neptune-precache-manager]]
- Deep analyze: `./run.sh backend-analyze neptune/precache-manager`

- Branch: `main` · commit `0f9e77ccfbd2`
- Languages: Go, Markdown, YAML, Protobuf
- Deprecation signals: 0 

## gRPC methods (sample)

- `proto/CdnManager.proto`
- `Get`
- `GetFreeAccessUrl`
- `GetFreeMp4Urls`
- `GetList`
- `GetMp4Urls`
- `GetUrl`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]
- `scrat/scrat` → [[Service-scrat-scrat]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
