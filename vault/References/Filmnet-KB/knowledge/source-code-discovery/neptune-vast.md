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
  - "neptune-vast"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-vast.md
source_sha: 235b8bd6cb7a4319114530b660c37cd21d86ab039f3984e375f048a8e8cbcb2c
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/vast

## Repository

- Namespace: `neptune`
- Repository: `vast`
- Local path: `source-repos/neptune/vast`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/vast` is a .NET 7 VAST/VMAP advertising service. It owns ad campaigns,
advertisements, targeting filters, MSISDN exceptions, VAST/VMAP ad selection,
impression tracking, impression reports, and worker-side campaign expiration
jobs.

This repository appears to be the backend owner for Anouk's `/vast-service`
domain.

## Confirmed From Code

### Solution / Projects

The solution file is `Neptune.Vast.sln`.

Projects include:

- `Vast.Api.Internal`
- `Vast.Api.Public`
- `Vast.Worker`
- `Vast.Application`
- `Vast.Application.Contract`
- `Vast.Domain`
- `Vast.Schema`
- `Vast.Infrastructure`
- `RedisConnectionManager`

### Technology Stack

- .NET 7.
- ASP.NET Core.
- REST APIs.
- gRPC public API.
- MediatR.
- Entity Framework Core and SQL Server.
- Elasticsearch/NEST.
- Redis and Komodo caching helpers.
- RabbitMQ/EasyNetQ through Neptune message broker helpers.
- Consul key/value configuration helper.
- Sentry.
- Quartz scheduled jobs.
- DeviceDetector.NET for impression user-agent parsing.
- VAST/VMAP schema classes.

### Runtime / Deployment

Deployable projects with Dockerfiles:

- `Vast.Api.Internal`
- `Vast.Api.Public`
- `Vast.Worker`

GitLab CI includes shared templates from `iac/cicd`:

- `vast/vast-build.yml`
- `vast/vast-dockerize.yml`
- `vast/vast-deploy.yml`

Runtime configuration can come from local JSON in `standalone` mode, Consul
key/value configs for local/stage/develop/default environments, or mounted
`config/appsettings.json` for `kuber-prod` in the worker.

The repository has a `Proto` submodule pointing to `neptune/grpc-contract` on
the `develop` branch.

### Internal Admin API

`Vast.Api.Internal` exposes REST controllers for backoffice/admin use:

- `advertisements`
- `campaigns`
- `categories`
- `impressions`
- `msisdnException`
- `video-contents`
- `__about`

Confirmed internal admin capabilities include:

- create, update, delete, list, and inspect advertisements
- upload/read advertisement poster image
- update and read advertisement filters
- create, update, delete, list, and inspect campaigns
- query categories and video contents for targeting/selection
- manage MSISDN exceptions, including CSV import/export
- view impression date histograms and stats reports

### Public API

`Vast.Api.Public` exposes:

- REST route `GET /Vast` returning VAST/VMAP XML.
- REST impression routes:
  - `GET /impressions/set/{id}/{impressionType?}`
  - `GET /impressions/error/{id}`
  - `GET /impressions/track/{id}`
- gRPC `VastService.GetVastJson`.

The public VAST selection request accepts targeting inputs such as tags, content
ID, related content IDs, playback time, MSISDN/IP exceptions, subscription plan,
specific use case, internet rate, and platform.

The public impression set route publishes an `AddImpressionMessage` to RabbitMQ.

### Worker / Messaging

`Vast.Worker` runs:

- RabbitMQ subscriber for `AddImpressionMessage`.
- Quartz scheduled job `CampaignJob`.
- Quartz scheduled job `ExpirationCheck`.

Confirmed worker behavior:

- consumes impression messages and stores impression data
- parses user-agent into device type, OS, browser, brand, and model
- deactivates campaigns that exceed max view count
- deactivates campaigns/advertisements after active-to expiration

### Domain Model / Data

Confirmed domain areas:

- campaigns
- advertisements
- advertisement content include/exclude filters
- advertisement tag include/exclude filters
- advertisement ISP/platform/subscription/MSISDN/IP exclude filters
- impressions
- MSISDN exceptions
- VAST/VMAP schema output

`VastDBContext` contains tables/entities for:

- `TblAdvertisement`
- `TblCampaign`
- `TblImpression`
- `TblMsisdnExceptions`
- `TblAdvertisementContentExc`
- `TblAdvertisementContentInc`
- `TblAdvertisementTagExc`
- `TblAdvertisementTagInc`
- `TblAdvertisementISPExc`
- `TblAdvertisementPlatformExc`
- `TblAdvertisementSubscriptionExc`
- `TblAdvertisementMsisdnExc`
- `TblAdvertisementIPAddressExc`

### Data Stores / Integrations

Confirmed dependencies by configuration/code:

- SQL Server
- Elasticsearch
- Redis
- RabbitMQ
- Consul
- Sentry
- CDN manager integration
- `neptune/grpc-contract`

### Tests

No dedicated test project was found in the initial scan.

## Inferred From Code

- This repository likely owns Anouk's `/vast-service` gateway prefix.
- `Vast.Api.Internal` is likely exposed to Anouk through the backoffice gateway.
- `Vast.Api.Public` is likely consumed by player/client playback flows to fetch
  VAST/VMAP ads and send impression tracking events.
- Impression ingestion is intentionally asynchronous: public API publishes
  RabbitMQ messages, worker consumes and persists them.
- CDN manager integration is likely used to resolve advertisement video file
  data/URLs.

## Needs Human Validation

- Which production hostnames route to `Vast.Api.Public`, `Vast.Api.Internal`,
  and `Vast.Worker`?
- Does `neptune/backofficeapigateway` route `/vast-service` to
  `Vast.Api.Internal`?
- Which clients or player layers call public `GET /Vast` or gRPC
  `GetVastJson`?
- Is VAST enabled for all platforms or only selected clients?
- Which targeting filters are active in production?
- Is impression click/error tracking implemented elsewhere, or are these routes
  intentionally placeholders?
- How are ad campaign changes approved before production?
- What is the official automated test strategy for VAST?

## Production Risks / Sensitive Areas

- The service affects advertising delivery, campaign pacing, and impression
  reporting.
- Broken VAST/VMAP output can affect playback ad behavior across clients.
- Worker/RabbitMQ failures can cause impression loss or delayed reports.
- Campaign expiration jobs can deactivate ads/campaigns automatically.
- Configuration files contain connection strings and secret-like values. These
  values must not be copied into the knowledge base.

## Suggested Knowledge Base Updates

- Treat `neptune/vast` as the confirmed VAST/VMAP advertising backend.
- Link it to Anouk VAST advertisements, campaigns, MSISDN exceptions, and
  impression reports.
- Keep public ad-serving hostnames and player integration points as open
  questions until validated by the backend/player teams.
