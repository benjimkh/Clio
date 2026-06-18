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
  - "filmnet-vod-filmnetvodtools"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-filmnetvodtools.md
source_sha: 98e2ee81964c8702a0e33774cdf2b025ede0b5c0cee7790299593af65e1fb0ec
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/filmnetvodtools

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/filmnetvodtools`
- Local path: `source-repos/filmnet-vod/filmnetvodtools`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`filmnetvodtools` is a legacy/mixed .NET tools repository, not a single
bounded service.

Operational status provided by Farzan:

- Only `FilmnetMessageWorkerService` is enabled and currently working.
- Other projects/tools in this repository are deprecated and should be ignored
  for production planning unless the engineering team explicitly reactivates
  them.

The repository contains historical/deprecated code for:

- WinForms and utility applications for VOD/CDN/file operations.
- EF Core scaffold/model libraries for several FilmNet/Neptune databases.
- RabbitMQ worker/consumer code for visit, watch-profile, SMS, search-log,
  cinema-online, content-change, IP, and subscription-tracker events.
- A gRPC code-check API for voucher/discount/subscription lookup.
- Migration and one-off tools for watch history, Redis, ClickHouse, origins,
  reports, voucher/discount generation, and search feeds.

## Technology

- Primary language: C#
- Runtime/frameworks observed:
  - .NET / ASP.NET Core style hosted workers
  - gRPC
  - WinForms
  - Entity Framework Core
  - SQL Server
  - RabbitMQ
  - Redis / StackExchange.Redis
  - ClickHouse helper code
  - Elasticsearch/NEST
  - Consul configuration helper
  - Sentry logging integration

## Major Projects Observed

- Active:
  - `FilmnetMessageWorkerService`: hosted worker that conditionally enables many
    RabbitMQ consumers based on configuration flags.
- Deprecated / ignore unless explicitly reactivated:
  - `FilmnetCDN`: older CDN/tooling project inside the main solution.
  - `Filmnet.VOD.FileManager`: WinForms tool for video-file/CDN metadata and
    FTP operations, including subtitle and metadata updates.
  - `FilmnetMessageHandler`: shared worker handlers, RabbitMQ consumers, Redis,
    SQL Server, ClickHouse, Searchia, notification, and IP helper logic.
  - `Filmnet.VOD.CodeCheck.Api`: gRPC API exposing code/subscription lookup.
  - `Filmnet.VOD.DiscountManager`: discount/voucher/subscription lookup logic
    backed by the Neptune subscription database.
  - `ClickHouseToWatchStat`: hosted worker style ETL from ClickHouse-related
    data into SQL/watch-stat storage.
  - `MigrateWatchDataToRedis`: one-off Redis migration/inspection tool.
  - `DiscountCodeGenerator` and `VoucherCodeGenerator`: code-generation
    utilities.
  - `FeedSearchya`: search feed utility.
  - `CleanOrigin` and `CopyOrigin`: origin-storage utility projects.
  - `FilmnetProjectConversion`, `UserWatchProfileMigration`,
    `FilmnetVisitMessage`: migration/compatibility utilities.
  - DB model/scaffold libraries:
    - `Db_Neptune_CdnManager`
    - `DB_Neptune_Vast`
    - `Filmnet.DB.Neptune_Subscription`
    - `Filmnet.DB.Neptune_WatchStats`
    - `Filmnet.DB.Neptune_Notification`
    - `Filmnet.DB.FilmnetElastic`

## Active Responsibility

- `FilmnetMessageWorkerService` is the only active/enabled service in this
  repository.
- It runs seven workers based on configuration:
  - `visit-worker`: consumes visit messages from RabbitMQ and fills the database
  - `playback-worker`: consumes playback messages from RabbitMQ and fills the
    database; this writes rows consumed by WatchStat
  - `sms-worker`: consumes SMS messages from RabbitMQ and sends SMS
  - `continuewatch-worker`: consumes playback messages from RabbitMQ and fills
    Redis
  - `searchlog-worker`: consumes search messages from RabbitMQ and fills the
    database
  - `iploader-worker`: consumes search client-IP messages from RabbitMQ and
    fills the database
  - `searchia-worker`: consumes content-change messages from RabbitMQ and calls
    Searchia APIs to update the Searchia index

## Deprecated / Ignored Responsibilities

The following capabilities exist in source but should be treated as deprecated
and ignored for production planning unless explicitly reactivated:

- gRPC code-check API and subscription lookup via `CheckCodeGrpcService`
- WinForms file manager and FTP/origin file-management utilities
- discount/voucher code generator utilities
- one-off migration utilities for watch data, Redis, ClickHouse, origins,
  reports, voucher/discount generation, and search feeds
- older CDN/tooling project paths

## APIs

### gRPC

Status: deprecated / ignore unless explicitly reactivated.

`Filmnet.VOD.CodeCheck.Api/Protos/codecheck.proto` defines
`CheckCodeGrpcService` with:

- `GetCodeData(CodeCheckRequest) returns (CodeCheckResponse)`
- `GetSubscription(SubscriptionRequest) returns (SubscriptionResponse)`

The code-check response includes voucher/discount policy fields such as policy
ID, status, active date range, calculation type, value, max price, available
subscription plans, and subscription plan ID.

The subscription response includes MSISDN, subscription dates, price/effective
amount, status, subscription plan ID, transaction reference, and payment
gateway.

## Data Stores And Integrations

Confirmed from source:

- SQL Server:
  - Scrat/catalog database
  - Neptune subscription database
  - Neptune notification database
  - Neptune watch-stat database
  - Neptune CDN manager database
  - Neptune VAST database
  - FilmnetElastic database/model
  - IP locator database
- RabbitMQ:
  - standard FilmNet VOD queues/exchanges
  - cinema-online queue/exchange
  - search-log queue/exchange
  - user-watch playback queue(s)
  - offline SMS queue/exchange
  - content-change queue(s)
- Redis:
  - watch-history/user-watch-profile cache and migration paths
  - distributed lock setup via RedLock
- Elasticsearch:
  - watch-profile/video metadata update paths
- ClickHouse:
  - watch-stat ETL/helper paths
- Searchia:
  - content-change search feed integration
- Kavenegar:
  - SMS sending settings and helper code
- FTP/origin endpoints:
  - used by file-management utilities
- Consul:
  - configuration source for worker deployment modes

## Deployment / Configuration

Observed configuration patterns:

- `DEPLOY_ENV` controls local/standalone/Consul/Kubernetes-style config
  loading.
- `standalone` uses local `appsettings.json`.
- `kuber-prod` reads `config/appsettings.json`.
- Other environments use Consul configuration JSON files.
- Worker behavior is toggled by boolean config flags such as:
  - `consumevisitmessage`
  - `consumevideocontentcomment`
  - `consumeuserwatchplayback`
  - `consumeipinfomessageservice`
  - `updateelasticwatchprofile`
  - `enableCinemaOnlineConsumer`
  - `enablesmssnder`
  - `enablesearchlog`
  - `enablesearchiaupdate`
  - `enablewatchhsitory`
  - `DartilIsActive`
  - `enablestorepurchaseconsumer`

Environment/config keys observed by name only:

- `ConnectionStrings:scratconnection`
- `ConnectionStrings:NotificationConnection`
- `ConnectionStrings:Notification`
- `ConnectionStrings:newwatchstatconnection`
- `ConnectionStrings:iplocatorconnection`
- `ConnectionStrings:NeptuneSubscription`
- `ConnectionStrings:FilmnetElastic`
- `ConnectionStrings:ElasticSearch`
- `Rabbit:hostname`
- `Rabbit:Port`
- `Rabbit:UserName`
- `Rabbit:Password`
- `Rabbit:VirtualHost`
- `RabbitCinemaOnline:hostname`
- `RabbitCinemaOnline:Port`
- `RabbitCinemaOnline:UserName`
- `RabbitCinemaOnline:Password`
- `RabbitCinemaOnline:VirtualHost`
- `RabbitVirtualHosts:*`
- `Redis:Host`
- `Redis:Port`
- `Redis:Connection`
- `Kavenegar:*`
- `SearchiaIndex`
- `BatchSize`
- `ExecuteInterval`

## Production Risk Notes

- This repository contains multiple credential-looking values and internal
  endpoints in source files and generated scaffold notes. Values were not copied
  into this knowledge base.
- The repo appears to mix production-impacting tools, migrations, DB models,
  experimental tests, and operational utilities in one solution.
- Several tools can directly modify SQL Server, Redis, CDN/file metadata, or
  queue processing outcomes. Human approval and environment isolation are
  required before running anything from this repo.
- Some code paths enable EF sensitive data logging.
- Some consumers use in-memory buffering and manual ack/nack behavior; failure
  semantics need production validation before changing them.
- Because only `FilmnetMessageWorkerService` is active, do not design new
  workflows around the deprecated APIs, WinForms tools, migration utilities, or
  generator projects from this repository.

## Current Role

- Active RabbitMQ message worker repository through `FilmnetMessageWorkerService`.
- Historical/deprecated toolbox for VOD, CDN, watch stats, subscription
  code-checking, and migration utilities. These historical parts should be
  ignored for current production planning.

## Needs Validation

- Exact production configuration values for each enabled worker flag.
- Owner/team for this repo and approval process for running operational tools.
- Secret cleanup and credential rotation status for checked-in values.
- Current deployment method for `FilmnetMessageWorkerService`.
- Whether the DB scaffold libraries are source of truth or generated snapshots.
