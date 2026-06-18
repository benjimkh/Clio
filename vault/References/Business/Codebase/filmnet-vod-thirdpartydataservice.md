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
  - "Backend scan: filmnet-vod/thirdpartydataservice"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/thirdpartydataservice
backend_vault_slug: filmnet-vod-thirdpartydataservice
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/thirdpartydataservice
---

# Backend scan: filmnet-vod/thirdpartydataservice

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/thirdpartydataservice`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/thirdpartydataservice`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `64fa75cc8118`
- Files scanned (cap): 37

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/thirdpartydataservice` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/thirdpartydataservice` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/thirdpartydataservice` |
| Branch | `develop` |
| Commit | `64fa75cc8118` |
| Vault scan | `References/Business/Codebase/filmnet-vod-thirdpartydataservice.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-thirdpartydataservice.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/thirdpartydataservice` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-thirdpartydataservice.md`

### Cross-repo codebases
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

- C#: 27 files
- JSON: 4 files
- YAML: 1 files

## Solution / projects

- `ThirdPartyDataService.sln`

### Projects
- `ThirdPartyDataService/ThirdPartyDataService.csproj`

## Entrypoints

- `ThirdPartyDataService/Program.cs`

## HTTP routes (sample)

- `__about`
- `exception/{versionString}`
- `info/{versionString}`
- `list`
- `sitemap`
- `v1/{apiKey}/content`
- `version`

## Infrastructure signals

- consul: 4 mention(s)

## Docker

- `ThirdPartyDataService/ci/Dockerfile`

## Cross-repo references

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
