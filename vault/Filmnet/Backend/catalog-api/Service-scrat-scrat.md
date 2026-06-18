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
  - "scrat/scrat"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: catalog-api
source_repo: clio
source_path: backend-vault-docs/catalog-api/Service-scrat-scrat.md
source_sha: de85a23bd3c12e55b8bed4f978ca3706c987cc0ec1fba1f1690a4668feb016f7
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: scrat/scrat
clio_mirror: false
---

# scrat/scrat

**Domain:** Core catalog & client API · **Topic:** [[catalog-api/README|catalog-api]]

## Filmnet role

Primary **catalog & client API** for Camila, Indra, and KMP — browse, detail, auth, packages.

## Tier-1 scan

- Full scan: [[scrat-scrat]]
- Deep analyze: `./run.sh backend-analyze scrat/scrat`

- Branch: `develop` · commit `762df8b97d5d`
- Languages: C#, JSON, YAML, SQL
- Deprecation signals: 26 · see [[Deprecated-Services-Map]]

## Entrypoints

- `toys/ElasticImportTest/Program.cs`
- `toys/ImdbCrawlerComsumer.Test/Program.cs`
- `CopyElastic/Program.cs`
- `src/WebSocket/Program.cs`
- `src/offlinetask/CronJob.Runner/Program.cs`
- `src/Api.Public/Program.cs`

## Related services

- `filmnet-vod/payment` → [[Service-filmnet-vod-payment]]
- `filmnet-vod/watchstat` → [[Service-filmnet-vod-watchstat]]
- `neptune/cdn-manager` → [[Service-neptune-cdn-manager]]
- `neptune/edge-manager` → [[Service-neptune-edge-manager]]
- `neptune/notification-management` → [[Service-neptune-notification-management]]
- `neptune/precache-manager` → [[Service-neptune-precache-manager]]
- `neptune/subscriptions` → [[Service-neptune-subscriptions]]
- `neptune/user-activity` → [[Service-neptune-user-activity]]
- `neptune/vast` → [[Service-neptune-vast]]
- `scrat/recommendation-system` → [[Service-scrat-recommendation-system]]

## See also

- [[Product-Model-Backend]]
- [[Journey-Map]]
- [[Filmnet-System-Map]]
