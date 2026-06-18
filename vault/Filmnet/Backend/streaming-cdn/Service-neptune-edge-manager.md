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
  - "neptune/edge-manager"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/Service-neptune-edge-manager.md
source_sha: 8788d481b850279986c91e5ca657be3a3322da3bb5d9443a6f6078e886842986
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/edge-manager
clio_mirror: false
---

# neptune/edge-manager

**Domain:** Streaming & CDN (edge) · **Topic:** [[streaming-cdn/README|streaming-cdn]]

## Filmnet role

Edge distribution and URL generation close to subscribers.

## Tier-1 scan

- Full scan: [[neptune-edge-manager]]
- Deep analyze: `./run.sh backend-analyze neptune/edge-manager`

- Branch: `main` · commit `1bea9f08d2fc`
- Languages: Go, Markdown, Protobuf
- Deprecation signals: 0 

## gRPC methods (sample)

- `proto/edge-manager.proto`
- `GetUrl`
- `GetUrls`
- `GetVast`
- `GetVasts`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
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
