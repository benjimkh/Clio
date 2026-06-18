---
tags:
  - filmnet
  - backend
  - operations
categories:
  - teams
  - backend
  - operations
aliases:
  - "filmnet-vod/filmnetvodtools"
created: 2026-06-18
cssclasses:
  - team-backend
  - clio-native
team: Backend
topic: operations
source_repo: clio
source_path: backend-vault-docs/operations/Service-filmnet-vod-filmnetvodtools.md
source_sha: 728aa0da78a4cef187a4168ac62b9c71c48f140de245da68df8d20d8b0ae31fa
synced_at: 2026-06-18T10:17:25+00:00
upstream_status: active
backend_repo_id: filmnet-vod/filmnetvodtools
clio_mirror: false
---

# filmnet-vod/filmnetvodtools

**Domain:** VOD admin & tooling · **Topic:** [[operations/README|operations]]

## Filmnet role

Internal VOD admin utilities and ops tooling.

## Tier-1 scan

- Full scan: [[filmnet-vod-filmnetvodtools]]
- Deep analyze: `./run.sh backend-analyze filmnet-vod/filmnetvodtools`

- Branch: `develop` · commit `59fa927e3cf1`
- Languages: C#, JavaScript, JSON, Markdown, Protobuf, YAML
- Deprecation signals: 3 · see [[Deprecated-Services-Map]]

## Entrypoints

- `FilmnetVisitMessage/Program.cs`
- `VoucherCodeGenerator/Program.cs`
- `MigrateWatchDataToRedis/Program.cs`
- `Filmnet.VOD.FileManager/Program.cs`
- `SimpleDashboard/Program.cs`
- `Filmnet.VOD.CodeCheck.Api/Program.cs`

## gRPC methods (sample)

- `Filmnet.VOD.CodeCheck.Api/Protos/codecheck.proto`
- `CodeCheckerTest/CdnManager.proto`
- `Get`
- `GetCodeData`
- `GetFreeAccessUrl`
- `GetFreeMp4Urls`
- `GetList`
- `GetMp4Urls`
- `GetSubscription`
- `GetUrl`

## Related services

- `filmnet-vod/watchstat` → [[Service-filmnet-vod-watchstat]]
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
