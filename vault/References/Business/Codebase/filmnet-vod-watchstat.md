---
tags:
  - filmnet
  - business
  - codebase
  - filmnetvod
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: filmnet-vod/watchstat"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/watchstat
backend_vault_slug: filmnet-vod-watchstat
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/watchstat
---

# Backend scan: filmnet-vod/watchstat

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/watchstat`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/watchstat`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `3d066c9f5af0`
- Files scanned (cap): 254

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/watchstat` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/watchstat` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/watchstat` |
| Branch | `develop` |
| Commit | `3d066c9f5af0` |
| Vault scan | `References/Business/Codebase/filmnet-vod-watchstat.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-watchstat.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/watchstat` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-watchstat.md`

### Cross-repo codebases
- `filmnet-vod/payment` → `References/Business/Codebase/filmnet-vod-payment.md`
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`
- `scrat/recommendation-system` → `References/Business/Codebase/scrat-recommendation-system.md`
- `scrat/scrat` → `References/Business/Codebase/scrat-scrat.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 212 files
- JSON: 11 files
- YAML: 1 files

## Solution / projects

- `Filmnet.VOD.WatchStat.sln`

### Projects
- `Filmnet.VOD.WatchStat.DB/Filmnet.VOD.WatchStat.DB.csproj`
- `Filmnet.VOD.CdnManager.DB/Filmnet.VOD.CdnManager.DB.csproj`
- `Filmnet.VOD.Filmnet_Scrat.DB/Filmnet.VOD.Filmnet_Scrat.DB.csproj`
- `Filmnet.VOD.Neptune_ACL.DB/Filmnet.VOD.Neptune_ACL.DB.csproj`
- `Filmnet.VOD.WatchStat.Test/Filmnet.VOD.WatchStat.Test.csproj`
- `Filmnet.VOD.Subscrition.DB/Filmnet.VOD.Subscrition.DB.csproj`
- `Filmnet.VOD.WatchStat.Application.Contract/Filmnet.VOD.WatchStat.Application.Contract.csproj`
- `Filmnet.VOD.FileManager.Api/Filmnet.VOD.FileManager.Api.csproj`
- `Filmnet.VOD.WatchStat.Common/Filmnet.VOD.Common.csproj`
- `Filmnet.VOD.WatchStat.Api/Filmnet.VOD.WatchStat.Api.csproj`
- `Filmnet.VOD.WatchStat.Application/Filmnet.VOD.WatchStat.Application.csproj`

## Entrypoints

- `Filmnet.VOD.WatchStat.Test/Program.cs`
- `Filmnet.VOD.FileManager.Api/Program.cs`
- `Filmnet.VOD.WatchStat.Api/Program.cs`

## HTTP routes (sample)

- `ContentReport/{supplierId}`
- `GetFtpServers/{id}`
- `GetServerGroup/{id}`
- `GetUserContentWatchData/{ContentId}/{UserId}`
- `GetVideo/{id}`
- `GetVideoFileByContent/{id}`
- `GetVideoFiles/{id}`
- `OverallContentReport`
- `SearchOnContent/{contentName}`
- `SetUserContentWatchData`
- `UpdateCdn`
- `__about`
- `api/v{version:apiVersion}/[controller]`
- `cinema-online/{msisdnin}`
- `exception/{versionString}`
- `info/{versionString}`
- `internalapi/[controller]`
- `login`
- `subscription-service`
- `version`

## Infrastructure signals

- sentry: 5 mention(s)
- consul: 4 mention(s)

## Docker

- `Filmnet.VOD.WatchStat.Api/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/payment`
- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
