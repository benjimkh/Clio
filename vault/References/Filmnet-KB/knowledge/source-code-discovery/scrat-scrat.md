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
  - "scrat-scrat"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-scrat.md
source_sha: ffb2cb25f6f27964d2b55452eaa5ea71dd94ca972cdfe77e469f985ed44ff4d8
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: scrat/scrat

## Repository

- Namespace: `scrat`
- Repository: `scrat`
- Local path: `source-repos/scrat/scrat`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`scrat/scrat` appears to be a core FilmNet .NET backend solution. It contains
public APIs, internal/backoffice APIs, content/catalog data access, playback URL
and access-token logic, Elasticsearch synchronization, async RabbitMQ consumers,
cron jobs, WebSocket/SignalR, and HLS key authorization.

## Confirmed From Code

### Technology Stack

- .NET 7 solution: `Scrat.sln`
- ASP.NET Core APIs
- Entity Framework Core 7 with SQL Server
- Elasticsearch via `NEST` / `Elasticsearch.Net`
- Redis via `StackExchange.Redis`
- FusionCache with Redis backplane
- RabbitMQ via `EasyNetQ`
- gRPC clients
- SignalR WebSocket service
- Quartz cron jobs
- Sentry logging/error reporting
- ASP.NET health checks for SQL Server, Redis, RabbitMQ, and Elasticsearch
- Swagger/Swashbuckle for API documentation

### Deployable Projects

The repository has Dockerfiles for:

- `src/Api.Public`
- `src/Api.Internal`
- `src/WebSocket`
- `src/HlsKeyAuthorization`
- `src/Synchronizer`
- `src/AsyncJob.Runner`
- `src/offlinetask/CronJob.Runner`

All Dockerfiles use a .NET 7 ASP.NET runtime image from FilmNet/Scrat private
registry and run the app as a non-root user.

### CI/CD

`.gitlab-ci.yml` includes pipeline definitions from `iac/cicd`:

- production API public
- production websocket
- production elastic synchronizer
- production API internal
- production consumer
- production jobs
- nightly equivalents for API public, websocket, synchronizer, API internal,
  consumer, and jobs

### Main Application Areas

Public API controllers include:

- access token
- bookmarks
- categories
- city/province
- client configuration
- comments
- gallery
- live stream
- multi-profile
- packages/subscriptions
- profile and continue watching
- search
- SSO
- survey
- tags
- tickets
- users
- video content
- video content playback
- video files and playback URLs
- widgets

Internal API controllers include:

- account/users/roles/menus/resources
- aliases
- categories
- channel/conductor/live stream controls
- city/province
- comments
- draft gallery/person
- gallery
- image files
- jobs
- people/person roles
- purchase/subscription
- supplier/supplier payments
- tags
- tickets
- tracker policies
- users
- video contents
- video content files
- video files
- wallet transactions
- widgets

### Data Domains

`ScratDbContext` includes EF models for:

- video contents
- video content files
- video content lists/items
- categories
- tags
- image files
- persons/person roles
- galleries
- widgets
- hyperlink menus
- users
- sessions
- SSO
- OTP
- user profiles
- comments
- tickets
- wallet transactions
- suppliers
- supplier stats/payments
- ISP policies
- client update
- festival
- tracker policies
- live stream channels/conductors
- video content similarity

### Search / Indexing

- Repository contains `Data.Elastic`.
- Public search can use Elasticsearch and/or Searchia based on configuration.
- `Synchronizer` consumes CDC changes for video content, categories, tags,
  person roles, and video content files, then updates Elasticsearch.
- `CopyElastic` and `SyncElasticWithDatabase` tools also exist.

### Playback / Authorization

- `HlsKeyAuthorization` exposes `hls-authentication/{tokenKey}`.
- Public API exposes playback-related routes such as:
  - `video-contents/{contentId}/files/{fileId}/playback`
  - `video-contents/{contentId}/files/{id}/url`
  - `video-contents/{contentId}/files/{id}/mp4-url`
- Playback code checks subscription/cinema-online access and Iran access rules.
- Playback URL generation integrates with CDN Manager and VAST.

### External / Internal Integrations

Confirmed integration names from code/config:

- `neptune/grpc-contract` as a git submodule under `Protos`
- Subscription gRPC
- Cinema Online ticket gRPC
- Payment gRPC
- Notification/SMS gRPC
- User Activity gRPC
- CDN Manager gRPC
- VAST gRPC
- Survey gRPC
- Watch Profile gRPC
- IP Locator gRPC
- Searchia
- Elasticsearch
- Redis
- RabbitMQ
- MongoDB cache
- Sentry
- Consul key/value helper
- GateKeeper for internal auth/RBAC
- Precache service
- Sotoon live stream service
- Intrack event tracking
- FTP for image/file persistence

### Async / Background Work

Async consumers/jobs include:

- IMDB crawler
- video content view counter
- video content rate consumer
- total comment counter
- tracker policy counter
- user watch profile consumer
- Neptune approved comment consumer
- Neptune content rate message consumer
- CDC synchronizer consumers for content/category/tag/person-role/file changes
- cron jobs for IMDB crawler and supplier payment

## Inferred From Code

- `scrat/scrat` is likely one of the core backend systems for public FilmNet app
  APIs and internal/admin workflows.
- `Api.Public` is likely consumed by Camila, Carla, Android, Android TV, and iOS
  clients.
- `Api.Internal` is likely consumed by Anil and/or other internal backoffice
  tools.
- `ScratDbContext` looks like a major catalog/user/admin relational database
  context.
- Elasticsearch is likely the read/search index for catalog/content discovery.
- `Synchronizer` likely maintains search/index consistency from SQL Server CDC.
- Subscription, payment, VAST, user activity, notification, CDN manager, and
  survey are externalized into Neptune or other services, with `scrat/scrat`
  acting as an orchestrating API layer for clients.

## Needs Human Validation

- Is `scrat/scrat` officially the core public/backend API for FilmNet?
- Which clients consume `Api.Public` directly?
- Which admin panels consume `Api.Internal`?
- Is `Api.Internal` used by Anil, Anouk, or both?
- Which SQL Server databases are behind `ScartMSSQL`, `ScartVideoFileMSSQL`,
  `CDNManagerMSSQL`, and `GateKeeperMSSQL`?
- Are config keys named `Scart*` intentionally spelled that way?
- Which Elasticsearch indexes are production-critical?
- Is Searchia still active, or legacy/fallback?
- What is the exact ownership split between `scrat/scrat`,
  `neptune/subscriptions`, `neptune/cdn-manager`, `neptune/vast`,
  `neptune/user-activity`, and `neptune/notification-management`?
- What is the production topology for each deployable project?
- Which tests are considered official? Only `toys/*Test` projects were found in
  the first scan.
- Which jobs/consumers are enabled in production versus legacy/commented paths?

## Production Risks / Sensitive Areas

- Playback authorization and URL generation
- Subscription and cinema-online access checks
- Payment gateway and direct-debit flows
- CDN Manager integration
- VAST ad integration during playback
- SQL Server to Elasticsearch synchronization
- Redis-backed session/profile/cache behavior
- RabbitMQ async counters and activity processing
- Internal GateKeeper/RBAC behavior
- Live stream conductor/Sotoon controls
- Client configuration and in-app update data

## Suggested Knowledge Base Updates

- Treat `scrat/scrat` as a confirmed .NET 7 backend solution.
- Mark it as a core backend candidate until human ownership/topology is
  validated.
- Add deployable components from this repository to the service map.
- Add confirmed integrations to the architecture and service maps.
- Add open questions for API consumers, production topology, database ownership,
  official test coverage, and enabled jobs.
