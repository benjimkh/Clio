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
  - "neptune/cdn-manager"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: streaming-cdn
source_repo: clio
source_path: backend-vault-docs/streaming-cdn/Service-neptune-cdn-manager.md
source_sha: 5b1a8bf45557cad1a434e8543d35f46e8ae91c4c748949405652079073e28ffb
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: neptune/cdn-manager
clio_mirror: false
---

# neptune/cdn-manager

**Domain:** Streaming & CDN · **Topic:** [[streaming-cdn/README|streaming-cdn]]

## Filmnet role

Origin packaging, file analyze, MP4/HLS metadata — upstream of edge playback URLs.

## Tier-1 scan

- Full scan: [[neptune-cdn-manager]]
- Deep analyze: `./run.sh backend-analyze neptune/cdn-manager`

- Branch: `develop` · commit `5672ffa48405`
- Languages: C#, JSON, YAML, Markdown, Protobuf, SQL
- Deprecation signals: 6 · see [[Deprecated-Services-Map]]

## Entrypoints

- `Worker.TranscodedJournalVideo/Program.cs`
- `VideoFilesInfo/Program.cs`
- `Internal.Api/Program.cs`
- `StorageMonitorAgent/Program.cs`
- `src/MediaDiagnostics/MediaDiagnostics.Api/Program.cs`
- `src/Presentation/Worker.DataPorter/Program.cs`

## gRPC methods (sample)

- `edge-manager.proto`
- `src/Presentation/Api/Protos/edge-manager.proto`
- `GetUrl`

## Related services

- `filmnet-vod/iplocator` → [[Service-filmnet-vod-iplocator]]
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
