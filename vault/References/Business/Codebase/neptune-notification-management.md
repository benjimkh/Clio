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
  - "Backend scan: neptune/notification-management"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: neptune/notification-management
backend_vault_slug: neptune-notification-management
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/notification-management
---

# Backend scan: neptune/notification-management

## Repository

- URL: `https://git.scratnet.com/neptune/notification-management`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/notification-management`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `277737e7cf08`
- Files scanned (cap): 161

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/notification-management` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/notification-management` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/notification-management` |
| Branch | `develop` |
| Commit | `277737e7cf08` |
| Vault scan | `References/Business/Codebase/neptune-notification-management.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/neptune-notification-management.md` |
| Deep analyze | `./run.sh backend-analyze neptune/notification-management` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/neptune-notification-management.md`

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/precache-manager` → `References/Business/Codebase/neptune-precache-manager.md`
- `neptune/subscriptions` → `References/Business/Codebase/neptune-subscriptions.md`
- `neptune/user-activity` → `References/Business/Codebase/neptune-user-activity.md`
- `neptune/vast` → `References/Business/Codebase/neptune-vast.md`

### Auto-learn (Clio)

When chat/graph answers are thin, Clio:
1. Resolves **Repo ID** / **Local clone** from this section
2. Reads controllers, gRPC, and `.proto` from the clone
3. Runs **14B** (LM Studio) and updates [[Code-analyzed features]] in this note

## Technology

- C#: 135 files
- JSON: 4 files
- YAML: 1 files

## Solution / projects

- `Neptune.Notification.sln`

### Projects
- `Providers.KavehNegar/Providers.Kavenegar.csproj`
- `mapsterHelper/MapsterGrpcMappers/MapsterGrpcMappers.csproj`
- `tests/Infrastructure.Test/Infrastructure.Test.csproj`
- `tests/Domain.Test/Domain.Test.csproj`
- `src/Application/Application.Contract/Application.Contract.csproj`
- `src/Application/Application/Application.csproj`
- `src/Infrastructure/Providers/Providers.csproj`
- `src/Infrastructure/Providers/Providers.Mediana/Providers.Mediana.csproj`
- `src/Infrastructure/Providers/Providers.Atieh/Providers.Atieh.csproj`
- `src/Infrastructure/Infrastructure/Infrastructure.csproj`
- `src/Domain/Domain/Domain.csproj`
- `src/Presentation/Api/Api.csproj`

## Entrypoints

- `src/Presentation/Api/Program.cs`

## HTTP routes (sample)

- `InTrackSSP`
- `__about`
- `exception/{versionString}`
- `info/{versionString}`
- `notification-pattern`
- `send`
- `version`
- `{id}`

## Database contexts

- `NotificationDbContext`

## Infrastructure signals

- sqlserver: 35 mention(s)
- consul: 4 mention(s)
- sentry: 2 mention(s)

## Docker

- `src/Presentation/Api/ci/Dockerfile`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
## Deprecated / legacy signals

Tier-1 detection: `[Obsolete]`, legacy folders/projects, deprecation comments, config flags.

| Kind | Symbol / hint | File | Related repos |
| --- | --- | --- | --- |
| csharp_obsolete | Obsolete | `src/Presentation/Api/Startup.cs`:46 | — |
| deprecation_comment | [Obsolete] | `src/Presentation/Api/Startup.cs`:46 | — |


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
