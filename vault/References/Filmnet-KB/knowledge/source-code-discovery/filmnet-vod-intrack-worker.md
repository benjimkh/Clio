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
  - "filmnet-vod-intrack-worker"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-intrack-worker.md
source_sha: d25622c3490936047d2769b2b146e76589c4f24322a26d32cd63c02a487893d4
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/intrack-worker

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/intrack-worker`
- Local path: `source-repos/filmnet-vod/intrack-worker`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`intrack-worker` is a .NET background worker/API shell that synchronizes FilmNet
user, subscription, payment, ticket, and playback data to the external InTrack
tracking API.

It reads source data from SQL Server databases, sends batches to InTrack REST
endpoints, and stores last-synced sequence positions in an `InTrackSyncQueue`
table.

## Technology

- C# / ASP.NET Core
- Background services
- HTTP client integration
- Dapper
- SQL Server via `Microsoft.Data.SqlClient`
- Polly retry policies
- OpenAPI in development

## Runtime Shape

Registered hosted services:

- `InTrackUserSyncWorker`
- `InTrackPlayBackSyncWorker`

Registered repositories/clients:

- `IIntegrationReadRepository`
- `IIntrackRepository`
- `IInTrackUserApi`

The project targets `.NET 9.0` in the scanned source.

## Confirmed Responsibilities From Code

- Sync users from Scrat `Users` rows by increasing `SeqId`.
- Sync user attributes derived from Neptune Subscription records.
- Sync successful payment transactions from
  `Neptune_Subscription.payment.TBL_PaymentTransaction`.
- Sync successful ticket/cinema transactions from
  `Neptune_Subscription.dbo.Transactions`.
- Run a daily playback sync after a configured UTC hour.
- Prepare playback sync data through stored procedure
  `dbo.PreparePlaybackSyncTemp`.
- Read playback event rows from `Watchstat.dbo.PlaybackSyncTemp`.
- Send data to InTrack batch endpoints.
- Persist last-synced sequence values in `InTrackSyncQueue`.

## InTrack API Integration

Observed API base pattern:

- `api/sdk/accounts/{LicenseCode}/{endpoint}`

Observed endpoints:

- `users`
- `usersBatch`
- `eventsBatch`

Observed event names:

- `PaymentTransaction`
- `TicketTransaction`
- `PlayBack`

Authentication:

- Bearer token from `InTrackSetting:ApiKey`

## Data Stores And Dependencies

Confirmed SQL Server connection names:

- `ConnectionStrings:IntrackConnection`
- `ConnectionStrings:ScratDbContextConnection`
- `ConnectionStrings:PlayBackDbContextConnection`

Confirmed database/table areas:

- Scrat users
- Neptune Subscription subscriptions
- Neptune Subscription payment transactions
- Neptune Subscription ticket/cinema transactions
- Watchstat playback sync temp data
- InTrack sync cursor table

Confirmed stored procedure:

- `dbo.PreparePlaybackSyncTemp`

## Sync Cursor State

`InTrackSyncQueue` tracks:

- `UserSeqId`
- `SubscriptionSeqId`
- `PaymentTransactionSeqId`
- `TicketTransactionSeqId`
- `PlayBackSeqId`
- `LastPlaybackRunAt`

## Deployment / Configuration

Important config keys by name only:

- `ConnectionStrings:IntrackConnection`
- `ConnectionStrings:ScratDbContextConnection`
- `ConnectionStrings:PlayBackDbContextConnection`
- `InTrackSetting:Host`
- `InTrackSetting:ApiKey`
- `InTrackSetting:LicenseCode`
- `InTrackWorkerSettings:PlaybackRunHourUtc`

## Relationship To Other Systems

Confirmed:

- Reads FilmNet user data from Scrat.
- Reads subscription/payment/ticket data from Neptune Subscription.
- Reads playback data from Watchstat.
- Sends marketing/analytics-style user and event data to InTrack.

Inferred:

- Supports customer analytics, segmentation, marketing automation, or external
  product analytics workflows managed through InTrack.

## Production Risk Notes

- The source appsettings contains credential-looking SQL connection strings and
  InTrack API configuration. Values were not copied into this knowledge base.
- Failed cursor updates after successful API calls can resend batches on retry.
- Playback sync is daily and depends on a temp table/stored procedure workflow.
- Some SQL is interpolated directly for ticket transaction paging; future
  changes should avoid introducing user-controlled values.
- InTrack API availability can delay external analytics/customer-sync freshness.

## Needs Validation

- Business owner for InTrack and exact downstream use cases.
- Whether InTrack is production-critical for CRM, marketing, analytics, or all
  of them.
- Production schedule and expected data freshness.
- Whether checked-in credentials have been removed/rotated.
- How duplicate events are handled by InTrack when batches are resent.
- Whether `InTrackSyncQueue` is initialized and monitored in production.
- Alerting/SLA for failed sync runs.
