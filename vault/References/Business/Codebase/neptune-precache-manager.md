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
  - "Backend scan: neptune/precache-manager"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: neptune/precache-manager
backend_vault_slug: neptune-precache-manager
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/precache-manager
---

# Backend scan: neptune/precache-manager

## Repository

- URL: `https://git.scratnet.com/neptune/precache-manager`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/precache-manager`
- Scan date: 2026-06-14
- Branch: `main`
- Commit: `0f9e77ccfbd2`
- Files scanned (cap): 34

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/precache-manager` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/precache-manager` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/precache-manager` |
| Branch | `main` |
| Commit | `0f9e77ccfbd2` |
| Vault scan | `References/Business/Codebase/neptune-precache-manager.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/neptune-precache-manager.md` |
| Deep analyze | `./run.sh backend-analyze neptune/precache-manager` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/neptune-precache-manager.md`

### Cross-repo codebases
- `neptune/cdn-manager` → `References/Business/Codebase/neptune-cdn-manager.md`
- `neptune/edge-manager` → `References/Business/Codebase/neptune-edge-manager.md`
- `neptune/notification-management` → `References/Business/Codebase/neptune-notification-management.md`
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

- Go: 22 files
- Markdown: 3 files
- YAML: 1 files
- Protobuf: 1 files

## Solution / projects


## gRPC / Protobuf

- `proto/CdnManager.proto`

Methods:
- `Get`
- `GetFreeAccessUrl`
- `GetFreeMp4Urls`
- `GetList`
- `GetMp4Urls`
- `GetUrl`

## Docker

- `Dockerfile`

## Cross-repo references

- `neptune/cdn-manager`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

_No `[Obsolete]`, legacy paths, or explicit deprecation markers found in tier-1 scan._


## README excerpt

# precache-manager

Go HTTP server that coordinates Filmnet edge precaching.

## What it does
- Validates requested `contentsID` in SQL Server (all-or-nothing).
- Retrieves m3u8 URLs from CDN Manager via gRPC.
- Extracts video titles from m3u8 URLs.
- Returns immediately with accepted status (202) after validation.
- Triggers caching in background by calling `precache-agent` on each edge.
- Waits 2 minutes after calling the first edge before contacting remaining edges.
- Receives edge status callbacks at `POST /api/v1/edge/status` and persists status per `(agent_id, url)`.

## Endpoints

### `GET /healthz`
Returns `ok` for health checks.

### `GET /dashboard`
HTML dashboard for status data (supports `status` and `title` query filters).

### `GET /dashboard/statuses`
HTML partial used for dashboard refresh.

### `POST /dashboard/reload`
Forces a reload of the status store from disk.

## Data flow and logic

### Precache (`POST /precache`)
1. Parse form data and validate `contentsID` as non-empty UUID list.
2. Resolve target edges:
   - If `domains` provided, ensure all exist.
   - Otherwise, load all active hot edges from the in-memory edge repository.
3. For each content ID, query SQL Server (Filmnet-Scrat) to map `contentID` to `VideoFileId`.
   - If any content is missing, fail the entire request.
4. Call CDN Manager `GetUrl` for each video file and collect m3u8 URLs.
5. Reply `202 Accepted` with the requested content IDs and edge list.
6. In background, call `precache-agent` on one hot edge per data center first, wait the configured delay, then contact the remaining edges concurrently (best-effort).

### Edge status (`POST /api/v1/edge/status`)
1. Parse the JSON payload into `CacheStatus`.
2. Validate required fields: `agent_id`, `url`, `status`, and `timestamp`.
3. Upsert the status keyed by `(agent_id, url)` in the status repository.
4. Persist the updated status store to disk at `PRECACHE_MANAGER_STATUS_STORE_PATH`.
5. If status is `failed`, log the failure de


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
