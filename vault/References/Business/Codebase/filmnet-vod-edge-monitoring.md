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
  - "Backend scan: filmnet-vod/edge-monitoring"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: filmnet-vod/edge-monitoring
backend_vault_slug: filmnet-vod-edge-monitoring
backend_local_path: /Users/benji/Desktop/Develop/backend/filmnet-vod/edge-monitoring
---

# Backend scan: filmnet-vod/edge-monitoring

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/edge-monitoring`
- Local path: `/Users/benji/Desktop/Develop/backend/filmnet-vod/edge-monitoring`
- Scan date: 2026-06-14
- Branch: `main`
- Commit: `b69fad989901`
- Files scanned (cap): 34

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `filmnet-vod/edge-monitoring` |
| Local clone | `/Users/benji/Desktop/Develop/backend/filmnet-vod/edge-monitoring` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/filmnet-vod/edge-monitoring` |
| Branch | `main` |
| Commit | `b69fad989901` |
| Vault scan | `References/Business/Codebase/filmnet-vod-edge-monitoring.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-edge-monitoring.md` |
| Deep analyze | `./run.sh backend-analyze filmnet-vod/edge-monitoring` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/filmnet-vod-edge-monitoring.md`

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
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

- C#: 19 files
- JSON: 3 files
- JavaScript: 2 files
- YAML: 1 files
- Protobuf: 1 files

## Solution / projects


### Projects
- `edge-monitoring.csproj`

## Entrypoints

- `Program.cs`

## gRPC / Protobuf

- `Proto/edge-monitoring.proto`

Methods:
- `SyncEdgeInfo`

## HTTP routes (sample)

- `show-edges`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
