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
  - "Backend scan: neptune/cdn-manager"
created: 2026-06-15
cssclasses:
  - clio-native
  - business-intel
topic: codebase
source_repo: clio
synced_at: 2026-06-15T15:31:49+00:00
clio_mirror: false
backend_repo_id: neptune/cdn-manager
backend_vault_slug: neptune-cdn-manager
backend_local_path: /Users/benji/Desktop/Develop/backend/neptune/cdn-manager
---

# Backend scan: neptune/cdn-manager

## Repository

- URL: `https://git.scratnet.com/neptune/cdn-manager`
- Local path: `/Users/benji/Desktop/Develop/backend/neptune/cdn-manager`
- Scan date: 2026-06-14
- Branch: `develop`
- Commit: `5672ffa48405`
- Files scanned (cap): 506

## Codebase reference

Clio **auto-learn** anchor — links this vault note to the local git clone for tier-1 scan and 14B deep analysis.

| Field | Value |
| --- | --- |
| Repo ID | `neptune/cdn-manager` |
| Local clone | `/Users/benji/Desktop/Develop/backend/neptune/cdn-manager` |
| Clone status | ready |
| Git URL | `https://git.scratnet.com/neptune/cdn-manager` |
| Branch | `develop` |
| Commit | `5672ffa48405` |
| Vault scan | `References/Business/Codebase/neptune-cdn-manager.md` |
| KB discovery | `References/Filmnet-KB/knowledge/source-code-discovery/neptune-cdn-manager.md` |
| Deep analyze | `./run.sh backend-analyze neptune/cdn-manager` |
| Tier-1 rescan | `./run.sh backend-scan --force` |

### Related vault

- [[Deprecated-Services-Map]]
- [[Filmnet-System-Map]]
- `References/Filmnet-KB/knowledge/source-code-discovery/neptune-cdn-manager.md`

### Cross-repo codebases
- `filmnet-vod/iplocator` → `References/Business/Codebase/filmnet-vod-iplocator.md`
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

- C#: 392 files
- JSON: 50 files
- YAML: 5 files
- Markdown: 2 files
- Protobuf: 2 files
- SQL: 1 files

## Solution / projects

- `CdnManager.sln`

### Projects
- `Worker.TranscodedJournalVideo/Worker.TranscodedJournalVideo.csproj`
- `VideoFilesInfo/VideoFilesInfo.csproj`
- `tests/MediaDiagnostics/MediaDiagnostics.IntegrationTests/MediaDiagnostics.IntegrationTests.csproj`
- `tests/MediaDiagnostics/MediaDiagnostics.UnitTests/MediaDiagnostics.UnitTests.csproj`
- `tests/MediaDiagnostics/MediaDiagnostics.BddTests/MediaDiagnostics.BddTests.csproj`
- `Internal.Api/Internal.Api.csproj`
- `StorageMonitorAgent/StorageMonitorAgent.csproj`
- `src/MediaDiagnostics/MediaDiagnostics.Infrastructure/MediaDiagnostics.Infrastructure.csproj`
- `src/MediaDiagnostics/MediaDiagnostics.Application/MediaDiagnostics.Application.csproj`
- `src/MediaDiagnostics/MediaDiagnostics.Api/MediaDiagnostics.Api.csproj`
- `src/MediaDiagnostics/MediaDiagnostics.Persistence/MediaDiagnostics.Persistence.csproj`
- `src/MediaDiagnostics/MediaDiagnostics.Domain/MediaDiagnostics.Domain.csproj`
- `src/Common/Common/Common.csproj`
- `src/Application/Application.Contract/Application.Contract.csproj`
- `src/Application/Application/Application.csproj`
- `src/Application/MessageContract/MessageContract.csproj`
- `src/Domain/Domain/Domain.csproj`
- `src/Presentation/Worker.DataPorter/Worker.DataPorter.csproj`
- `src/Presentation/Worker.Origin/Worker.Origin.csproj`
- `src/Presentation/Worker.Office/Worker.Office.csproj`
- `src/Presentation/Worker.Office.Uploader/Worker.Office.Uploader.csproj`
- `src/Presentation/Api/Api.csproj`
- `src/Presentation/Worker.Stats/Worker.Stats.csproj`
- `src/Presentation/CdnManager.MessageConsumerHelper/CdnManager.MessageConsumerHelper.csproj`
- `src/Presentation/Api.Auth/Api.Auth.csproj`

## Entrypoints

- `Worker.TranscodedJournalVideo/Program.cs`
- `VideoFilesInfo/Program.cs`
- `Internal.Api/Program.cs`
- `StorageMonitorAgent/Program.cs`
- `src/MediaDiagnostics/MediaDiagnostics.Api/Program.cs`
- `src/Presentation/Worker.DataPorter/Program.cs`
- `src/Presentation/Worker.Origin/Program.cs`
- `src/Presentation/Worker.Office/Program.cs`
- `src/Presentation/Worker.Office.Uploader/Program.cs`
- `src/Presentation/Api/Program.cs`
- `src/Presentation/Worker.Stats/Program.cs`
- `src/Presentation/Api.Auth/Program.cs`

## gRPC / Protobuf

- `edge-manager.proto`
- `src/Presentation/Api/Protos/edge-manager.proto`

Methods:
- `GetUrl`

## HTTP routes (sample)

- `Check`
- `GetDetailsAsync/{id}/{ver}`
- `TranscodeProfileDetailAsync/{transcodeProfileId:long}`
- `__about`
- `__health`
- `analyze`
- `api/media-diagnostics`
- `assign-backup-server/{id:long}`
- `assign-origin-server/{id:long}`
- `backup-servers`
- `bandwidth`
- `bandwidth/real-time`
- `by-content-id`
- `by-play-url`
- `cache_Data`
- `contents/top-hits`
- `contents/top-hits/real-time`
- `d9806cc0b2a44f84bc6a89c94d2b4e42`
- `history`
- `origin-servers`
- `ready`
- `reports`
- `retry/{id}`
- `server-groups`
- `setdefaultrow/{id:long}`
- `sorttranscodeprofilebyid`
- `transcode-profile`
- `transcode-profile-detail`
- `version`
- `video-files`
- `video-files-Details`
- `{firstIteme:int}/{secondItem:int}`
- `{id:guid}`
- `{id:long}`
- `{id}`
- `{runId:guid}`
- `{runId:guid}/sync-preview`
- `{transcodeProfileEntityId:long}`

## Database contexts

- `CdnManagerDbContext`
- `MediaDiagnosticsDbContext`
- `SourceFilmnetScratDbContext`

## Infrastructure signals

- sqlserver: 316 mention(s)
- rabbitmq: 16 mention(s)
- redis: 7 mention(s)
- consul: 5 mention(s)
- sentry: 5 mention(s)

## Docker

- `docker-compose.yml`
- `Internal.Api/ci/Dockerfile`
- `src/MediaDiagnostics/MediaDiagnostics.Api/Dockerfile`
- `src/Presentation/Worker.Origin/ci/Dockerfile`
- `src/Presentation/Api/ci/Dockerfile`
- `src/Presentation/Worker.Stats/ci/Dockerfile`
- `src/Presentation/Api.Auth/ci/Dockerfile`

## Cross-repo references

- `filmnet-vod/iplocator`
- `neptune/edge-manager`
- `neptune/notification-management`
- `neptune/precache-manager`
- `neptune/subscriptions`
- `neptune/user-activity`
- `neptune/vast`
- `scrat/recommendation-system`
- `scrat/scrat`
## Deprecated / legacy signals

Tier-1 detection: `[Obsolete]`, legacy folders/projects, deprecation comments, config flags.

| Kind | Symbol / hint | File | Related repos |
| --- | --- | --- | --- |
| deprecation_comment | [Obsolete("Use Duration instead", false)] | `Internal.Api/Models/FileAnalyzeViewModel.cs`:25 | — |
| deprecation_comment | [Obsolete("Use Duration instead", false)] | `Internal.Api/Models/FileAnalyzeViewModel.cs`:54 | — |
| deprecation_comment | // ToDo - Refactor => Use GUID instead of long for client | `Internal.Api/Controllers/VideoFileController.cs`:123 | — |
| csharp_obsolete | Use Width | `src/Domain/Domain/VideoFile/Mp4EdgeUrl.cs`:24 | — |
| deprecation_comment | [Obsolete("Use Width")] | `src/Domain/Domain/VideoFile/Mp4EdgeUrl.cs`:24 | — |


## README excerpt

# Media Diagnostics

Standalone media diagnostics service for the `CdnManager` solution. It checks consistency between database metadata and files expected on origin storage without performing any destructive sync.

## Runtime

- Target framework: `.NET 10` (`net10.0`)
- Pinned SDK: `10.0.108` via [`global.json`](/abs/path/c:/Users/m.allahverdi/source/repos/cdn-manager/global.json)
- SDK analyzers: enabled with `AnalysisLevel=latest` for `src/MediaDiagnostics/*`

## Structure

- `src/MediaDiagnostics/MediaDiagnostics.Api`: HTTP API, Swagger, endpoint contracts.
- `src/MediaDiagnostics/MediaDiagnostics.Application`: pipeline orchestration, DTOs, interfaces.
- `src/MediaDiagnostics/MediaDiagnostics.Domain`: runs, files, issues, enums, value models.
- `src/MediaDiagnostics/MediaDiagnostics.Infrastructure`: play URL parsing, Dapper access, FTP adapter, validators.
- `src/MediaDiagnostics/MediaDiagnostics.Persistence`: EF Core context for diagnostic tables.
- `tests/*`: unit, integration, and BDD-style coverage.

## Endpoints

- `POST /api/media-diagnostics/by-content-id`
- `POST /api/media-diagnostics/by-play-url`
- `GET /api/media-diagnostics/{runId}`
- `GET /api/media-diagnostics/history`
- `GET /api/media-diagnostics/{runId}/sync-preview`

## History Query

`GET /api/media-diagnostics/history` now supports database-backed pagination, filtering, and sorting.

Supported query parameters:
- `skipCount`
- `resultCount`
- `contentId`
- `videoFileUniqId`
- `videoFileId`
- `status`
- `fromDate`
- `toDate`
- `sortBy`
- `descending`

Defaults:
- `skipCount=0`
- `resultCount=20`
- `sortBy=CreatedAt`
- `descending=true`

Examples:
```http
GET /api/media-diagnostics/history?contentId=884eeaca-7aa3-4752-b690-f3d1953ae77a
GET /api/media-diagnostics/history?videoFileId=12345
GET /api/media-diagnostics/history?videoFileUniqId=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx
GET /api/media-diagnostics/history?fromDate=2026-05-01&toDate=2026-05-30
GET /api/media-diagnostics/history?status=Failed&


## Business capabilities

_Tier-1 scan — branch from `config/backend_repos.yaml` (`develop` default; `main` for edge-monitoring, edge-manager, precache-manager). See [[Deprecated-Services-Map]]._
