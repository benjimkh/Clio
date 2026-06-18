---
tags:
  - filmnet
  - tech
  - filmnet-kb
categories:
  - teams
  - tech
  - filmnet-kb
aliases:
  - "filmnet-vod-watchstat"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-watchstat.md
source_sha: 2cd1d38070bf676bc1b51b7528beaae368d45d0138e80e648a6b3b299020192f
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/watchstat

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/watchstat`
- Local path: `source-repos/filmnet-vod/watchstat`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`watchstat` is a .NET WatchStat API/service for user watch resume, watched
content lists, continue-watching lists, continue-watch flags, and supplier
watch reports.

Operational status provided by Masih:

- Only `Filmnet.VOD.WatchStat.Api` is used.
- It is the canonical gRPC read service for users' watch history, resume, and
  continue-watch data.
- Scrat `Api.Public` consumes this service.
- Playback workers in `filmnet-vod/filmnetvodtools` write the rows consumed by
  WatchStat.

The source exposes both gRPC and REST endpoints and reads watch-stat data
primarily from SQL Server/stored procedures.

## Technology

- C# / ASP.NET Core
- gRPC
- REST API with API versioning
- Entity Framework Core / SQL Server
- ADO.NET stored procedure helpers
- Consul configuration helper
- Sentry logging
- Swagger/OpenAPI when enabled
- Dockerfile for API deployment

## Major Projects Observed

- `Filmnet.VOD.WatchStat.Api`
  - main gRPC/REST API
- `Filmnet.VOD.WatchStat.Application`
  - watch resume, supplier reports, subscription/file-manager helpers
- `Filmnet.VOD.WatchStat.Application.Contract`
  - API contracts and DTOs
- `Filmnet.VOD.WatchStat.DB`
  - Watchstat EF models and ADO helpers
- `Filmnet.VOD.Filmnet_Scrat.DB`
  - Scrat EF model snapshots
- `Filmnet.VOD.CdnManager.DB`
  - CDN Manager EF model snapshots
- `Filmnet.VOD.Subscrition.DB`
  - Neptune Subscription EF model snapshots
- `Filmnet.VOD.Neptune_ACL.DB`
  - Neptune ACL EF model snapshots
- `Filmnet.VOD.FileManager.Api`
  - adjacent file/subscription/auth API in the same repo; not part of the
    confirmed active production scope

## Confirmed Responsibilities From Code

- Get last playback/resume position for a user and content.
- Get user watched-content list by user/profile with paging.
- Get continue-watching list by user/profile with paging.
- Set continue-watch flag for a user/profile/content.
- Return supplier content reports and overall supplier watch reports.
- Read watch resume data through stored procedure `GetUserContentResumeInfo`.
- Read user watched content through stored procedure `GetUserContents`.
- Read continue-watch rows through SQL query/helper logic.
- Enrich watched-content results with video content metadata from Scrat data.

## gRPC API

Implemented service: `WatchProfileService`.

Observed gRPC methods:

- `GetUserContentWatchData`
- `SetUserContentWatchData`
- `GetUserWatchList`
- `GetUserContinueWatchList`
- `SetUserContinueWatchFlag`

The `.csproj` references `Protos/watch-stat/WatchStat.proto`, but the proto file
was not visible in the initial file listing and needs validation.

## REST API

### WatchProfileController

Base route:

- `api/v{version}/WatchProfile`

Observed endpoints:

- `GET GetUserContentWatchData/{ContentId}/{UserId}`
- `POST SetUserContentWatchData`

### SupplierController

Base route:

- `internalapi/Supplier`

Observed endpoints:

- `GET ContentReport/{supplierId}`
- `GET OverallContentReport`

Supplier report queries support optional `fromDate` and `toDate` and normalize
them to Asia/Tehran-style day boundaries.

## Data Stores And Dependencies

Confirmed SQL Server dependencies:

- Watchstat database
- Scrat database
- CDN Manager database
- Neptune Subscription database
- Neptune ACL database

Confirmed table/model areas:

- user watch profiles
- continue-watch profile rows
- supplier content reports
- content visit statistics
- video content and supplier metadata
- subscription/payment model snapshots
- CDN/video-file model snapshots
- ACL users/roles/resources model snapshots

## Deployment / Configuration

Observed deployment/config pattern:

- separate gRPC and REST Kestrel ports via `Url:GrpcPort` and `Url:RestPort`
- `DEPLOY_ENV=standalone`: reads `appsettings.json`
- debug: local Consul config
- `stage`: stage Consul config
- `kuber`: develop Consul config
- `kuber-prod`: mounted `config/appsettings.json`
- default non-debug: Consul config

Important config keys by name only:

- `ConnectionStrings:WacthStatConnectionSql`
- `ConnectionStrings:FilmnetScratConnectionSql`
- `Url:Ip`
- `Url:GrpcPort`
- `Url:RestPort`
- `SetupSwaggerApiDocumentation`
- `AboutControllerRateLimiter:*`
- Sentry logging settings

## Relationship To Other Systems

Confirmed:

- Reads Watchstat data and Scrat metadata.
- Supplier reports depend on supplier/content/watch data.
- Provides watch-resume and watched/continue-watch data to callers over gRPC
  and REST.

Inferred:

- Consumed by Scrat `Api.Public` for continue watching, resume playback, and
  history.
- Overlaps historically with deprecated `filmnet-vod/filmnetvodtools`
  worker/migration paths. Farzan confirmed only `FilmnetMessageWorkerService`
  is active in that repository; other tools should be ignored for current
  production planning.

## Production Risk Notes

- Watch/resume/history data is user-facing and affects playback UX.
- Supplier reports may affect business/finance/content reporting.
- Source includes credential-looking connection strings in scaffold notes,
  generated context code, test code, and appsettings. Values were not copied
  into this knowledge base.
- Some EF contexts enable sensitive-data logging.
- The service relies on stored procedures and DB shape; DBA validation is
  important before changes.

## Needs Validation

- Whether `Filmnet.VOD.FileManager.Api` in this repo is deployed or legacy.
- Where the canonical `WatchStat.proto` file is maintained.
- Current SLA and ownership for watch history and continue-watching accuracy.
- Official test coverage and staging data strategy.
- Secret cleanup/rotation status for checked-in credential-looking values.
