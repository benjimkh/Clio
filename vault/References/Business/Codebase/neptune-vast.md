---
tags:
  - filmnet
  - business
  - codebase
  - neptune
  - develop
categories:
  - references
  - business
aliases:
  - "Backend scan: neptune/vast"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: neptune/vast
backend_vault_slug: neptune-vast
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/vast
---

# Backend scan: neptune/vast

## Repository

- URL: `https://git.scratnet.com/neptune/vast`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/vast`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `7cb22e8939c5`
- Files scanned (cap): 363

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/vast` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/vast` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/vast` |
| Branch | `develop` |
| Commit | `7cb22e8939c5` |
| Vault scan | `References/Business/Codebase/neptune-vast.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/neptune-vast.md` |
| Deep analyze | `./run.sh backend-analyze neptune/vast` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/neptune-vast.md`

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 323 files
- JSON: 19 files
- YAML: 1 files

## Solution / projects

- `Neptune.Vast.sln`

### Projects
- `src/Application/Vast.Application.Contract/Contract.csproj`
- `src/Application/Vast.Application/Application.csproj`
- `src/Infrastructure/Vast.Infrastructure/Infrastructure.csproj`
- `src/Infrastructure/RedisConnectionManager/RedisConnectionManager.csproj`
- `src/Domain/Vast.Domain/Domain.csproj`
- `src/Domain/Vast.Schema/Schema.csproj`
- `src/Presentation/Vast.Worker/Worker.csproj`
- `src/Presentation/Vast.Api.Internal/Api.Internal.csproj`
- `src/Presentation/Vast.Api.Public/Api.Public.csproj`

## Entrypoints

- `src/Presentation/Vast.Worker/Program.cs`
- `src/Presentation/Vast.Api.Internal/Program.cs`
- `src/Presentation/Vast.Api.Public/Program.cs`

## HTTP routes (sample)

- `Create`
- `Delete/{id}`
- `GetList`
- `Update/{id}`
- `Vast`
- `__about`
- `advertisements`
- `campaigns`
- `categories`
- `csv/export`
- `csv/import`
- `error/{id}`
- `exception/{versionString}`
- `impressions`
- `info/{versionString}`
- `msisdnException`
- `reports/date-histogram`
- `reports/stats`
- `set/{id}/{impressionType:int?}`
- `track/{id}`
- `version`
- `video-contents`
- `{id}`
- `{id}/filters`
- `{id}/poster-image`

## Infrastructure signals

- elasticsearch: 15 mention(s)
- consul: 12 mention(s)
- redis: 11 mention(s)
- rabbitmq: 9 mention(s)
- sentry: 9 mention(s)

## Docker

- `src/Presentation/Vast.Worker/ci/Dockerfile`
- `src/Presentation/Vast.Api.Internal/ci/Dockerfile`
- `src/Presentation/Vast.Api.Public/ci/Dockerfile`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
