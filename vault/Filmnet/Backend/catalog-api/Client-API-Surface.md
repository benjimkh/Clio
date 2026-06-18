---
tags:
  - filmnet
  - backend
  - catalog-api
categories:
  - teams
  - backend
  - catalog-api
aliases:
  - "Client API surface"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: catalog-api
source_repo: clio
source_path: backend-vault-docs/catalog-api/Client-API-Surface.md
source_sha: 04f37c310d6333ef7cabb3bd1ed89cf7012da049b116cba5da63079f88048d0b
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
clio_mirror: false
---

# Client API surface (scan-inferred)

`scrat/scrat` is the primary **catalog & client API** backend for Filmnet clients. Use tier-1 scan notes for controllers/gRPC; run `./run.sh backend-analyze scrat/scrat` for 14B depth.

## scrat/scrat

- Vault: [[scrat-scrat]] · `References/Business/Codebase/scrat-scrat.md`
- Languages: C#, JSON, YAML, SQL
- Entrypoints: `toys/ElasticImportTest/Program.cs`, `toys/ImdbCrawlerComsumer.Test/Program.cs`, `CopyElastic/Program.cs`, `src/WebSocket/Program.cs`, `src/offlinetask/CronJob.Runner/Program.cs`, `src/Api.Public/Program.cs`
- Cross-refs: `filmnet-vod/payment`, `filmnet-vod/watchstat`, `neptune/cdn-manager`, `neptune/edge-manager`, `neptune/notification-management`, `neptune/precache-manager`, `neptune/subscriptions`, `neptune/user-activity`

## scrat/recommendation-system

- Vault: [[scrat-recommendation-system]] · `References/Business/Codebase/scrat-recommendation-system.md`
- Entrypoints: —

## Product surfaces

| Surface | Backend dependency |
| --- | --- |
| Camila (web) | Browse, detail, packages via scrat + payment |
| Indra / KMP | Same APIs + ExoPlayer URLs from CDN stack |
| Carla (TV web) | Simpler MP4 paths |
