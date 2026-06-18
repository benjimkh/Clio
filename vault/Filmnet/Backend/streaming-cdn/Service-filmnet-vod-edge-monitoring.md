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
  - "filmnet-vod/edge-monitoring"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/Service-filmnet-vod-edge-monitoring.md
source_sha: 8a72286767a298a57da868f153984099f9cc69543d53b4d4781b9ec01ac80fdc
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/edge-monitoring
clio_mirror: false
---

# filmnet-vod/edge-monitoring

**Domain:** Streaming ops & monitoring · **Topic:** [[streaming-cdn/README|streaming-cdn]]

## Filmnet role

Streaming ops monitoring and health signals.

## Tier-1 scan

- Full scan: [[filmnet-vod-edge-monitoring]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/edge-monitoring`

- Branch: `main` · commit `b69fad989901`
- Languages: C#, JSON, JavaScript, YAML, Protobuf
- Deprecation signals: 0 

## Entrypoints

- `Program.cs`

## gRPC methods (sample)

- `Proto/edge-monitoring.proto`
- `SyncEdgeInfo`

## Related services

- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
