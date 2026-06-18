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
  - "filmnet-vod-edge-monitoring"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-edge-monitoring.md
source_sha: 6e70861fd64671cee61a56d72f4ff7d7e16a27bc3fbc3ec812c2e3d3da30cdea
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/edge-monitoring

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/edge-monitoring`
- Local path: `source-repos/filmnet-vod/edge-monitoring`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`edge-monitoring` is a .NET edge monitoring dashboard and background polling
service for CDN edge nodes.

It reads edge metadata from the CDN Manager SQL Server database, polls edge
stats URLs, keeps an in-memory live view, optionally writes metrics to InfluxDB,
and optionally syncs active edge data to an Edge Manager service over gRPC.

## Technology

- C# / ASP.NET Core
- Razor MVC views
- Background services
- SQL Server via `Microsoft.Data.SqlClient`
- HTTP polling of edge stats endpoints
- InfluxDB client
- gRPC client generated from local proto
- Kestrel configuration

## Runtime Shape

The application registers these hosted services:

- `UseCaseListRefreshService`
- `EdgeListRefreshService`
- `FetchEdgeStatsService`
- `SendToManagerService`

It also serves a Razor dashboard through the default route:

- `{controller=show-edges}/{action=Index}/{id?}`

## Confirmed Responsibilities From Code

- Load edge records from CDN Manager table `dbo.Edges` for a configured data
  center.
- Load use-case/color metadata from CDN Manager table `dbo.UseCaseType`.
- Track edge type groups: hot, warm, cold, and archive.
- Poll each parent edge `StatsUrl` with a short HTTP timeout.
- Parse edge stats and calculate live metrics such as active connections,
  request rate, response time, outbound bytes, and per-use-case traffic.
- Maintain an in-memory dashboard model through `IDataHolder`.
- Render a live edge dashboard that refreshes through HTMX-style partial
  requests.
- Optionally write edge and traffic metrics to InfluxDB.
- Optionally send edge activity data to an Edge Manager gRPC endpoint.

## Dashboard Behavior

The dashboard displays grouped edge status and traffic for:

- hot edges
- warm edges
- cold edges
- archive edges

Observed dashboard data includes:

- data center name
- edge domain
- active state
- error state
- active connections
- request per second
- outbound bytes per second
- response time
- per-use-case / internet-price traffic columns

## gRPC Integration

Local proto:

- `Proto/edge-monitoring.proto`

Implemented client:

- `EdgeManager.EdgeManagerClient`

Observed RPC:

- `SyncEdgeInfo(EdgeInfoList) returns (SyncResult)`

Sent fields include:

- data center index
- ISP/use-case name
- edge domain
- active connections
- edge type
- internet price

## Data Stores And Dependencies

Confirmed SQL Server dependency:

- CDN Manager database through `ApplicationSetting:CDNConnectionString`

Confirmed tables:

- `dbo.Edges`
- `dbo.UseCaseType`

Confirmed external/service dependencies:

- edge stats URLs stored in CDN Manager
- InfluxDB, when `SendDataToInflux` is enabled
- Edge Manager gRPC service, when `SendDataToManager` is enabled

## Deployment / Configuration

Important config keys by name only:

- `ApplicationSetting:CDNConnectionString`
- `ApplicationSetting:DataCenterName`
- `ApplicationSetting:DataCenterId`
- `ApplicationSetting:RefreshEdgeIntervalSec`
- `ApplicationSetting:SendDataToInflux`
- `ApplicationSetting:InfluxConnectionString`
- `ApplicationSetting:InfluxToken`
- `ApplicationSetting:InfluxOrg`
- `ApplicationSetting:InfluxBucket`
- `ApplicationSetting:SendDataToManager`
- `ApplicationSetting:EdgeManagerUrl`
- `Kestrel:*`

The project targets `.NET 10.0` in the scanned source.

## Relationship To Other Systems

Confirmed:

- Reads CDN edge configuration from CDN Manager data.
- Sends traffic and edge metrics to InfluxDB when enabled.
- Can send live edge load information to an Edge Manager gRPC service.

Inferred:

- Complements `neptune/cdn-monitoring-manager`, which appears to consume edge
  health/load data for CDN edge selection/routing.
- Supports operations visibility for CDN delivery and data-center edge health.

## Production Risk Notes

- This service depends on direct CDN Manager database access and edge stats URL
  availability.
- The dashboard exposes live operational CDN data; access control and network
  exposure need validation.
- Source contains credential-looking configuration values in appsettings. Values
  were not copied into this knowledge base.
- Edge polling runs on a one-second cadence; production load and timeout
  behavior should be validated before changing polling logic.
- Influx line protocol is assembled manually; use-case names and tag/field
  escaping should be reviewed before adding new labels.

## Needs Validation

- Production deployment location and owner.
- Whether dashboard access is internal-only and protected by network/auth rules.
- Which Edge Manager implementation receives `SyncEdgeInfo`.
- Relationship and runtime data flow with `neptune/cdn-monitoring-manager`.
- Current InfluxDB dashboards/alerts consuming `edge_metrics` and
  `traffic_metrics`.
- Whether `.NET 10.0` target is intentional for production.
- Official test coverage and staging validation process.
