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
  - "filmnet-vod-iplocator"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-vod-iplocator.md
source_sha: 7e6b65009060d92d7d83860105929b36f40eb22d384fdaf95f3a0ddcdfca24d4
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: filmnet-vod/iplocator

## Repository

- URL: `https://git.scratnet.com/filmnet-vod/iplocator`
- Local path: `source-repos/filmnet-vod/iplocator`
- Scan status: initial read-only source scan completed
- Scan date: 2026-05-15

## High-Level Classification

`iplocator` is a .NET IP location service. It exposes gRPC methods for IP
descriptor lookup and Iranian-IP checks, plus authenticated REST endpoints for
ISP range management.

It keeps IP/CIDR ranges in memory using interval-tree structures and reloads
them from SQL Server periodically.

## Technology

- C# / ASP.NET Core
- gRPC
- REST controller for ISP range management
- SQL Server
- In-memory interval tree/range cache
- Basic authentication for REST ISP endpoints
- Consul configuration helper
- Sentry logging
- Dockerfile for API deployment

## Deployable Projects

- `Filmnet.VOD.IpLocator.Api`
  - main gRPC/REST service
- `Filmnet.VOD.IpLocator.Updator`
  - one-off/import utility for DB-IP CSV data

## Confirmed Responsibilities From Code

- Load Iranian IP ranges from `dbip_lookup` where country is `IR`.
- Load active ISP-specific ranges from `ISPRangeInfo`.
- Keep ISP ranges in memory with sync-token based refresh logic.
- Cache IP lookup results in memory for a short period.
- Return a descriptor containing country and ISP information for an IP.
- Return whether an IP is Iranian.
- Allow authenticated ISPs to retrieve and update their IP ranges.
- Write ISP range history rows to `ISPRangeInfoHistory`.
- Normalize CIDR/IP ranges into numeric min/max ranges.

## API Surface

### gRPC

Implemented service class: `IpLocatorService`.

Observed methods:

- `GetDescriptor`
  - validates IP address
  - returns country and ISP fields
  - treats local/loopback host IPs as Iranian
  - defaults to US-like response on lookup error
- `IsIranian`
  - validates IP address
  - returns boolean Iranian result

The `.csproj` references `Protos/IpLocatorGrpc.proto`, but the proto file was
not visible in the initial file listing and needs validation.

### REST

Controller: `ISPController`

- `GET /ISP/Range`
  - returns ranges for the authenticated ISP key
- `PUT /ISP/Range`
  - updates ranges for the authenticated ISP key and stores history

REST endpoints use Basic authentication backed by `ISPRangeInfo.PasswordHash`.
gRPC requests bypass this Basic-auth check when content type is
`application/grpc`.

## Data Stores

SQL Server database: `IpLocator` inferred from config/source.

Tables referenced:

- `dbip_lookup`
- `ISPRangeInfo`
- `ISPRangeInfoHistory`

Key fields observed:

- IP start/end integer values
- country
- ISP key
- ISP name
- range JSON data
- total count
- sync token
- password hash
- active flag
- client IP for range-update history

## Runtime Behavior

- On service start, `RepeatedLoadIPBackgroundService` initializes Iranian IP
  ranges.
- It then repeatedly loads ISP ranges from SQL Server.
- Refresh interval is controlled by `ISPRefreshDurationMin` with jitter.
- IP lookup first checks ISP-specific ranges, then falls back to country ranges.
- Lookup result cache uses an in-memory cache with short expiration.

## Configuration

Observed config keys by name only:

- `Url:Ip`
- `Url:GrpcPort`
- `Url:RestPort`
- `IPlocatorSQLConnection`
- `ISPRefreshDurationMin`
- Sentry logging settings
- Consul configuration file paths

Deployment/config flow follows the common FilmNet pattern:

- `standalone`: local `appsettings.json`
- debug: local Consul config
- `stage`: stage Consul config
- `kuber`: develop Consul config
- default non-debug: Consul config

## Relationship To Other Systems

Likely consumers:

- playback/location restrictions
- CDN/routing or edge decisions
- analytics/reporting enrichment
- payment/subscription fraud/risk checks
- admin ISP range maintenance tools

These are inferred from service purpose and prior FilmNet architecture notes;
actual consumers must be validated from production routing and code references.

## Production Risk Notes

- The source includes credential-looking SQL connection strings in appsettings
  and import utility code. Values were not copied into this knowledge base.
- `IsIranianAsync` returns true on exception, which may be intentional fail-open
  behavior but needs product/security validation.
- REST range update directly changes ISP range data; it should require clear
  ownership, authentication, audit, and rollback procedures.
- The importer utility references a local DB-IP CSV path and direct database
  connection; it should not be run without explicit approval.

## Needs Validation

- Active production consumers of the gRPC service.
- Whether fail-open Iranian behavior is intentional.
- Whether ISP range updates are used by external ISPs, internal infra, or both.
- Where the missing/linked protobuf contract is maintained.
- Data freshness SLA for DB-IP and ISP ranges.
- Owner/team for IP locator data and range updates.
- Deployment topology and scaling model, especially memory warmup time.
- Secret cleanup/rotation status for checked-in credential-looking values.
