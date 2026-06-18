---
tags:
  - filmnet
  - general
  - filmnet-kb
categories:
  - teams
  - general
  - filmnet-kb
aliases:
  - "services"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/services.md
source_sha: 3e4e18ecc63e45949066874c8a4d337fd4a5af598a12aef815e5e88ed34455dd
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Services Knowledge Base

> Status: early scaffold. Fill incrementally with the backend, DevOps, Infra,
> and DBA teams.

## Purpose

This file maps FilmNet services, responsibilities, dependencies, ownership, and
production risks for product and engineering planning.

## Known Platform Capabilities

- OTT / VOD playback
- microservice backend architecture with gRPC contracts between services
- Scrat `Api.Public` as the main REST API consumed by all client applications
- content catalog
- user profiles
- subscription access
- subscription/entitlement/playback-authorization calculation in
  `neptune/subscriptions`, sent to Scrat over gRPC
- playback JWT authorization is not currently used
- CDN delivery
- admin operations through Anouk and Anil
- target migration toward one new admin panel replacing Anouk and Anil
- content publishing and transcoding workflow
- notification management
- CDN management and monitoring
- precache management
- VAST / video advertising
- user activity tracking
- GA4/InTrack product analytics; `neptune/ga4worker` is not active
- recommendation system
- shared gRPC contracts
- FilmnetMessageWorkerService from `filmnet-vod/filmnetvodtools`; other
  projects/tools in that repo are deprecated and ignored
- Bale bot entrypoint for FilmNet web-app/contact capture
- payment platform, PSP callbacks, direct-debit, and store-purchase processing
- REST/JWT subscription facade for third-party/client subscription operations
- IP locator and ISP range management
- campaign landing / festival registration frontend
- third-party catalog/content export with signed CDN URLs
- WatchStat API for resume, watch history, continue-watch, and supplier reports
- CDN edge monitoring dashboard, Influx metrics, and Edge Manager sync
- InTrack external analytics/customer data synchronization
- newer admin frontend for identity, CMS, payments, IPO/assets, localization,
  KYC, and system jobs
- manual bulk operations console tooling for catalog/CDN actions

## Service Template

Copy this section for each known backend or platform service.

### Service Name

...

### Responsibility

...

### API Type

- REST
- GraphQL
- gRPC
- internal only
- unknown

### Dependencies

- database:
- redis/cache:
- message broker:
- external APIs:
- other services:

### Owned By

...

### Runtime / Deployment

- environment:
- deployment system:
- scaling model:

### Data Stores

...

### Criticality

- low
- medium
- high
- critical

### Feature Impact Examples

...

### Known Risks

...

### Open Questions

- ...

## Domains Needing Production Validation

Source scans identified likely owners for many domains. The remaining work is
to validate production routing, ownership, and source-of-truth boundaries with
the engineering teams.

- authentication and user/profile: `scrat/scrat`, `neptune/backofficeapigateway`
- subscription/entitlement/payment/cinema online: `neptune/subscriptions`,
  with legacy/public API integration through `scrat/scrat`, and payment
  platform responsibilities in `filmnet-vod/payment`; third-party/client
  subscription facade behavior appears in
  `filmnet-vod/filmnet.vod.subscription`; Kamran Abdi owns payment and
  subscription domains
- content/catalog/search/widgets: `scrat/scrat`, Anil, Anouk, Elasticsearch
- video file manager/transcode/CDN URL generation: `neptune/cdn-manager`;
  Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager and transcoder-related
  backend work
- playback authorization: `scrat/scrat`, `neptune/cdn-manager`, CDN auth layer
- recommendation/content similarity: `scrat/recommendation-system`,
  `scrat/scrat` similarity data
- notifications/SMS: `neptune/notification-management`
- analytics/BI: GA4, InTrack, Metabase, Firebase/Metrix on Android, Sentry,
  Anouk reports, MIS/SSRS reports; `neptune/ga4worker` is not active
- VAST / advertising: `neptune/vast`
- CDN monitoring/routing: `neptune/cdn-monitoring-manager`
- precache operations: `neptune/precache-manager`,
  `neptune/precache-agent`
- backoffice gateway and ACL: `neptune/backofficeapigateway`
- newer admin frontend surface: `filmnet-v2/filmnet-admin-panel`; intended
  replacement for Anil and Anouk; backend owner is Mohammad Allah Verdi
  ("Mohammad CDN"), exact backend repo/API needs validation
- shared gRPC contracts: `neptune/grpc-contract`
- active FilmnetMessageWorkerService in `filmnet-vod/filmnetvodtools`; other
  projects/tools in that repository are deprecated and ignored
- manual catalog/CDN bulk operations tooling: `filmnet-vod/bulkactions`
- Bale bot and web-app entrypoint: `filmnet-vod/filmnet-bot`
- payment platform, PSP clients, direct debit, and store purchases:
  `filmnet-vod/payment`
- payment-side gift subscription, SSO subscription, and subscription campaign
  SMS configuration appears in `filmnet-vod/payment` on `prod`; runtime status
  needs validation
- REST/JWT subscription facade over Neptune subscription gRPC:
  `filmnet-vod/filmnet.vod.subscription`
- IP locator and ISP range management: `filmnet-vod/iplocator`
- campaign landing and festival registration frontend:
  `filmnet-v2/custom-landing`
- third-party catalog/content export: `filmnet-vod/thirdpartydataservice`
- watch resume/history/continue-watch and supplier reports:
  `filmnet-vod/watchstat`
- InTrack user, transaction, and playback event sync:
  `filmnet-vod/intrack-worker`
- CDN edge monitoring dashboard and live edge metrics:
  `filmnet-vod/edge-monitoring`

## Cross-System Relationship Notes

### Subscription And Payment Boundary

Source-code scans show subscription/payment responsibilities spread across:

- `neptune/subscriptions`
- `filmnet-vod/payment`
- `filmnet-vod/filmnet.vod.subscription`
- legacy/public integration paths in `scrat/scrat`

Current interpretation:

- `neptune/subscriptions` appears to own a major subscription/payment/cinema
  online service boundary.
- `filmnet-vod/payment` owns payment provider integrations, callbacks, gRPC
  payment APIs, direct-debit, store-purchase handling, and payment-side worker
  configuration.
- `filmnet-vod/filmnet.vod.subscription` is a REST/JWT facade over Neptune
  subscription gRPC, especially for client/third-party subscription operations.
- Kamran Abdi is the human owner for payment and subscription domains.
- User subscription state lives in the Neptune subscription database/table area.
- Saman gateway lives in `neptune/subscriptions`; other gateways live in
  `filmnet-vod/payment`.
- Active gateways include Saman, Vandar, Tara, Digipay, Mellat, Ozonpay, and
  Snappay.
- Cafe Bazaar and Myket store purchase support is active.
- `filmnet-vod/filmnet.vod.subscription` is active for external third-party
  access to subscription plans, including partners such as Netbox.

Needs validation:

- detailed payment-provider runbooks and reconciliation flow
- whether `XApiKey` middleware in `filmnet.vod.subscription` is intentionally
  unused

### Watch / Activity / Analytics Boundary

Observed related systems:

- `filmnet-vod/watchstat`: resume, watch history, continue-watch, supplier
  reports
- `neptune/user-activity`: bookmarks, ratings, comments
- `filmnet-vod/intrack-worker`: syncs users, subscription/payment/ticket data,
  and playback events to InTrack
- `neptune/ga4worker`: GA4 payload helper/stub
- Android clients: Firebase/Metrix/Sentry integrations

Needs validation:

- source of truth for each analytics/event type
- which systems write watch/resume data
- which reports are business-critical
- owner for InTrack data freshness and duplicate-event policy

Confirmed details:

- WatchStat is the canonical gRPC read service for resume/history and continue
  watching.
- Playback workers in `filmnet-vod/filmnetvodtools` write rows consumed by
  WatchStat.
- `filmnet-vod/intrack-worker` is active; backend sends the data and marketing
  uses it.
- InTrack retries endlessly until it receives HTTP 200 and currently has no
  failure alerts.

### CDN / Delivery Operations Boundary

Observed related systems:

- `neptune/cdn-manager`: video files, playback URL generation, CDN auth, worker
  flows
- `neptune/cdn-monitoring-manager`: Edge Manager / edge URL selection
- `filmnet-vod/edge-monitoring`: edge dashboard, Influx metrics, Edge Manager
  sync
- `neptune/precache-manager` and `neptune/precache-agent`: cache warming
- `filmnet-vod/bulkactions`: manual CDN/catalog operational helper

Needs validation:

- production data flow between edge-monitoring and Edge Manager
- current Influx/Grafana dashboards and alert ownership
- cache invalidation and precache trigger ownership
- production approval process for manual bulk/CDN actions

Human owner:

- Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager and transcoder-related
  backend work.

Confirmed details:

- CDN Manager `Worker.Origin` is active in production.
- The active transcode queue is `neptune_cdn_manager_transcode_video_file`.
- CDN Manager maps Scrat video content file data by `FileId` from
  `VideoContentFile`.
- CDN Manager maps VAST video-file URL generation by `FileId` from
  `Advertisment`.
- Edge/origin/server-group changes are owned by DevOps.
- Edge monitoring data is sent every second from Asiatech and TCI data centers.
- Current content-temperature rules are: exclusive content is hot, older
  exclusive content is warm, other new content is cold, and all other content is
  archive.
- `neptune/precache-manager` is active; humans and automation trigger
  `/precache`, default target is hot edges, and failed status uses Telegram
  alerting.

### Admin Surfaces

Observed admin/backoffice surfaces:

- `scrat/anil`
- `neptune/anouk`
- `filmnet-v2/filmnet-admin-panel`
- placeholder repos: `filmnet-vod/admin-panel`, `filmnet-vod/iplocator-panel`

Target direction:

- The new admin panel is intended to replace both Anil and Anouk, leaving
  FilmNet with one admin surface.
- Mohammad Allah Verdi ("Mohammad CDN") owns the backend for the new admin
  panel.

Needs validation:

- module-by-module migration and cutover plan from Anil/Anouk to the new admin
  panel
- exact backend repo/API backing `filmnet-v2/filmnet-admin-panel`
- whether `filmnet-v2/filmnet-admin-panel` is production, staging, or still
  under development
- whether placeholder panel repos are reserved, abandoned, or missing code on
  another branch

## Known Source Repositories

The high-level service map is tracked in:

- `knowledge/systems/service-map.md`

The repository inventory is tracked in:

- `knowledge/systems/source-repositories.md`

Source-code discovery notes:

- `knowledge/source-code-discovery/scrat-scrat.md`
- `knowledge/source-code-discovery/scrat-anil.md`
- `knowledge/source-code-discovery/neptune-anouk.md`
- `knowledge/source-code-discovery/neptune-backofficeapigateway.md`
- `knowledge/source-code-discovery/neptune-subscriptions.md`
- `knowledge/source-code-discovery/neptune-vast.md`
- `knowledge/source-code-discovery/neptune-cdn-manager.md`
- `knowledge/source-code-discovery/neptune-cdn-monitoring-manager.md`
- `knowledge/source-code-discovery/neptune-precache-manager.md`
- `knowledge/source-code-discovery/neptune-precache-agent.md`
- `knowledge/source-code-discovery/neptune-grpc-contract.md`
- `knowledge/source-code-discovery/neptune-user-activity.md`
- `knowledge/source-code-discovery/neptune-notification-management.md`
- `knowledge/source-code-discovery/neptune-cdndasbord.md`
- `knowledge/source-code-discovery/neptune-ga4worker.md`
- `knowledge/source-code-discovery/scrat-camila.md`
- `knowledge/source-code-discovery/scrat-carla.md`
- `knowledge/source-code-discovery/scrat-indra.md`
- `knowledge/source-code-discovery/scrat-recommendation-system.md`
- `knowledge/source-code-discovery/filmnet-vod-filmnetvodtools.md`
- `knowledge/source-code-discovery/filmnet-vod-filmnet-bot.md`
- `knowledge/source-code-discovery/filmnet-vod-payment.md`
- `knowledge/source-code-discovery/filmnet-vod-filmnet-vod-subscription.md`
- `knowledge/source-code-discovery/filmnet-vod-iplocator.md`
- `knowledge/source-code-discovery/filmnet-v2-custom-landing.md`
- `knowledge/source-code-discovery/filmnet-vod-thirdpartydataservice.md`
- `knowledge/source-code-discovery/filmnet-vod-watchstat.md`
- `knowledge/source-code-discovery/filmnet-vod-edge-monitoring.md`
- `knowledge/source-code-discovery/filmnet-v2-filmnet-mobile-kmp.md`
- `knowledge/source-code-discovery/filmnet-vod-intrack-worker.md`
- `knowledge/source-code-discovery/filmnet-v2-filmnet-admin-panel.md`
- `knowledge/source-code-discovery/filmnet-vod-admin-panel.md`
- `knowledge/source-code-discovery/filmnet-vod-bulkactions.md`
- `knowledge/source-code-discovery/filmnet-vod-iplocator-panel.md`

Known active repositories include:

- `neptune/anouk`
- `neptune/notification-management`
- `neptune/cdndasbord`
- `neptune/subscriptions`
- `neptune/cdn-manager`
- `neptune/grpc-contract`
- `neptune/vast`
- `neptune/cdn-monitoring-manager`
- `neptune/user-activity`
- `neptune/precache-agent`
- `neptune/precache-manager`
- `neptune/backofficeapigateway`
- `neptune/ga4worker`
- `scrat/anil`
- `scrat/camila`
- `scrat/carla`
- `scrat/scrat`
- `scrat/indra`
- `scrat/recommendation-system`
- `filmnet-vod/filmnetvodtools`
- `filmnet-vod/filmnet-bot`
- `filmnet-vod/payment`
- `filmnet-vod/filmnet.vod.subscription`
- `filmnet-vod/iplocator`
- `filmnet-v2/custom-landing`
- `filmnet-vod/thirdpartydataservice`
- `filmnet-vod/watchstat`
- `filmnet-vod/edge-monitoring`
- `github/benjimkh/Filmnet-KMP`
- `filmnet-vod/intrack-worker`
- `filmnet-v2/filmnet-admin-panel`
- `filmnet-vod/admin-panel`
- `filmnet-vod/bulkactions`
- `filmnet-vod/iplocator-panel`

## Source-Code Findings: scrat/scrat

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 7` backend solution.
- Contains deployable projects for public API, internal API, WebSocket, HLS key
  authorization, Elasticsearch synchronizer, async job runner, and cron job
  runner.
- Uses SQL Server through Entity Framework Core.
- Uses Elasticsearch for catalog/search data.
- Uses Redis for cache/session/profile-related storage.
- Uses RabbitMQ/EasyNetQ for async jobs and counters.
- Uses gRPC clients for subscription, payment, notification/SMS, user activity,
  CDN manager, VAST, survey, watch profile, and IP locator integrations.
- Uses Sentry and health checks.
- Uses `neptune/grpc-contract` as a git submodule under `Protos`.

Inferred:

- Core public/backend API for FilmNet clients.
- `Api.Public` serves all clients: web, TV web, Android, Android TV, and iOS.
- `Api.Internal` serves Anil only.
- `Synchronizer` likely keeps Elasticsearch in sync from SQL Server CDC.

Validated by Masih:

- `HlsKeyAuthorization`, `AsyncJob.Runner`, and `CronJob.Runner` are not used.
- Searchia is active and primary.
- There are no official production-quality test projects.

Needs validation:

- Exact background consumers/jobs active in production.

## Source-Code Findings: scrat/anil

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- React/TypeScript admin frontend.
- Uses Ant Design, Redux, Redux Saga, React Router hash routing, Axios, and
  webpack.
- Static build is served by nginx.
- Production config points to `https://filmnet-api-internal.scratnet.com`.
- Development/nightly config points to `https://api-internal.fnightly.com`.
- Uses bearer access token from `localStorage`.
- Menu visibility is based on user roles/menus.
- Contains admin pages for catalog, video files, widgets, users/RBAC, comments,
  tickets, subscriptions, purchases, payment reports, discount codes, suppliers,
  tracker policies, public users, channels, and conductors.

Inferred:

- Anil consumes `scrat/scrat` `Api.Internal`.
- Anil is a frontend/backoffice client, not a backend service.

Validated by Masih:

- Active production modules: comments, video content, widgets, casts, tags, and
  categories.
- Used by the content team and call center.
- Hardcoded nightly transcoding endpoints are not used because nightly has no
  transcoding.
- Hardcoded quiz API IP is not used.

## Source-Code Findings: neptune/anouk

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- React/TypeScript/Vite admin frontend.
- Uses Material UI, CASL, Axios, React Intl, Recharts, Video.js, and VAST/VMAP
  client libraries.
- Static build is served by nginx.
- Kubernetes namespace is `neptune`; service name is `anouk`.
- Production config uses `VITE_API_URL=https://api-v3.scratnet.com/`.
- Production config uses `VITE_API_INTERNAL=https://cdn-internal.scratnet.com`.
- Nightly config uses `VITE_API_URL=https://backoffice-gateway.fnightly.com`.
- Defines gateway/service prefixes for ACL, CDN manager, cinema online,
  customer management, subscription, suppliers, survey, user activity, VAST,
  video content, watch stats, widget, and MIS/SSRS reports.
- Uses CASL resources from auth state for route permissions.

Inferred:

- Anouk is the newer modular admin frontend for Neptune/backoffice services.
- `api-v3.scratnet.com` is the production backoffice gateway.
- Anouk consumes gateway/service-prefixed APIs rather than directly consuming
  Scrat `Api.Internal` like Anil.

Validated by Masih:

- Active production modules: CDN transcoding, subscription, cinema online, and
  VAST.
- Active gateway prefixes are owned by CDN Manager, subscriptions, and VAST.
- No Anil modules have migrated to Anouk.
- Survey is intentionally disabled in Anouk's main route list.

Needs validation:

- Whether hardcoded internal IP sessions are still active.

## Source-Code Findings: neptune/backofficeapigateway

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 7` backoffice API gateway and ACL/auth solution.
- Uses Ocelot, Ocelot Polly provider, and SwaggerForOcelot.
- Contains `Gateway`, `Authentication.Api`, ACL data tier, Redis/OTP, JWT token,
  route-checking, resource synchronizer, service layer, and tests.
- Uses SQL Server through Entity Framework Core for ACL users, roles, resources,
  and request logs.
- Uses Redis for OTP and token/session-related storage.
- Uses Consul key/value configuration outside standalone mode.
- Uses Sentry logging and includes RabbitMQ helper dependencies.
- Has a `Protos` submodule pointing to `neptune/grpc-contract`.
- Gateway login supports OTP login, password login, and password reset.
- `Authentication.Api` also supports change password and logout.
- JWT payload resources are used for route-level authorization in the gateway.
- `Authentication.ResourceSynchronizer` reads Swagger JSON URLs and syncs
  downstream routes into ACL resources.
- Checked-in standalone Ocelot routes include `/video-content-service` and
  `/acl-service`.

Inferred:

- Backend counterpart for Anouk's gateway/service-prefix model.
- `api-v3.scratnet.com` is the production gateway hostname used by Anouk.
- `backoffice-gateway.fnightly.com` is not used.
- Full routing is stored in nightly Consul and production ConfigMap.

Validated by Masih:

- This repo is the production service behind `api-v3.scratnet.com`.
- `Authentication.Api` is a separate app.
- ACL service is the source of truth for Anouk permissions.
- Adding a new gateway route means adding it to Ocelot.
- RabbitMQ request logging is not active in production.
- Review of secret/configuration handling with DevOps; secret values must not be
  copied into the knowledge base.

## Source-Code Findings: neptune/subscriptions

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET` subscription, payment, voucher/discount, and cinema online ticketing
  service.
- Main deployables are `Subscription.Api`, `Subscription.Api.Internal`,
  `Subscription.Web`, and `Subscription.Worker`.
- `Subscription.Api` exposes gRPC services for subscriptions and cinema online
  tickets.
- `Subscription.Api.Internal` exposes REST admin APIs for subscription plans,
  plan groups, discounts, vouchers, subscriptions, cinema online tickets, ticket
  discounts, ticket vouchers, and reports.
- `Subscription.Web` exposes payment page/callback routes under
  `/payment-gateway-v3`.
- `Subscription.Worker` consumes RabbitMQ messages for voucher generation,
  discount generation, used discount handling, and activation SMS.
- Uses SQL Server, Elasticsearch, Redis, RabbitMQ, Consul configuration, Sentry,
  gRPC, MediatR, Dapper, EF Core, and Quartz.
- Integrates with SMS notification gRPC service.
- Integrates with Cafe Bazaar and Myket for in-app purchase validation.
- Payment integration code exists for Saman, Vandar, Tara, and Digipay refund
  flows.
- Domain entities include subscriptions, subscription plans/groups, discounts,
  vouchers, used codes, cinema tickets, user tickets, transactions, VAT, and
  automation SMS logs.
- Uses `neptune/grpc-contract` as a `Protos` submodule.

Inferred:

- Owns Anouk's `/subscription-service` and
  `/subscription-service/cinema-online` route prefixes.
- `Subscription.Api.Internal` is routed through the backoffice gateway for
  Anouk.
- `Subscription.Api` is consumed by Scrat `Api.Public` through gRPC.
- `Subscription.Web` is the payment gateway/callback
  surface.

Validated by Masih:

- Subscription deployables do not have direct production hostnames; Scrat
  `Api.Public` calls them over gRPC and Anouk reaches internal APIs through
  backoffice gateway/Ocelot.
- Active gateways include Saman, Vandar, Tara, Digipay, Mellat, Ozonpay, and
  Snappay.
- Cafe Bazaar and Myket in-app purchase paths are production-active.
- Netbox SSO exists and Homa SSO is planned.
- User subscription state is stored in the Neptune subscription database/table
  area.
- Notification jobs send messages after subscription/cinema-online purchase and
  when less than three days remain on a subscription.
- Official test strategy is manual QA in nightly before production.

## Source-Code Findings: neptune/vast

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 7` VAST/VMAP advertising service.
- Main deployables are `Vast.Api.Internal`, `Vast.Api.Public`, and
  `Vast.Worker`.
- `Vast.Api.Internal` exposes REST admin APIs for advertisements, campaigns,
  categories, video contents, impressions/reports, and MSISDN exceptions.
- `Vast.Api.Public` exposes `GET /Vast`, impression tracking routes, and gRPC
  `VastService.GetVastJson`.
- Public VAST requests accept targeting inputs such as tags, content ID, related
  content IDs, playback time, MSISDN/IP exceptions, subscription plan, specific
  use case, internet rate, and platform.
- Public impression route publishes `AddImpressionMessage` to RabbitMQ.
- `Vast.Worker` consumes impression messages and parses user-agent/device data.
- `Vast.Worker` runs Quartz jobs to deactivate campaigns that exceed max view
  count and campaigns/advertisements that pass active-to expiration.
- Uses SQL Server, Elasticsearch, Redis, RabbitMQ, Consul configuration, Sentry,
  MediatR, EF Core, DeviceDetector.NET, and Quartz.
- Contains VAST/VMAP schema classes.
- Uses `neptune/grpc-contract` as a `Proto` submodule.

Inferred:

- Owns Anouk's `/vast-service` route prefix.
- `Vast.Api.Internal` is routed through the backoffice gateway for Anouk.
- `Vast.Api.Public` is consumed by Scrat `Api.Public`.
- CDN manager integration resolves advertisement video file data/URLs.

Validated by Masih:

- Public production hostname is `vast2.filmnet.ir`.
- VAST is configurable per ad from Anouk.
- Active targeting filters are content, IP, ISP, platform, and content tag.
- View impressions are sent to VAST public API.
- Campaign changes are made by the content team.
- There is no automated test strategy; VAST is manually tested.
- Whether impression click/error tracking is implemented elsewhere or still
  placeholder behavior.
- Official automated test strategy.

## Source-Code Findings: neptune/cdn-manager

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET` CDN/video-file/transcoding and playback URL management service.
- Main deployables include `Internal.Api`, `Api`, `Api.Auth`, `Worker.Origin`,
  and `Worker.Stats`.
- Additional tools/workers include `Worker.DataPorter`, `Worker.Office`,
  `Worker.Office.Uploader`, `Worker.TranscodedJournalVideo`,
  `StorageMonitorAgent`, and `VideoFilesInfo`.
- `Internal.Api` exposes REST admin APIs for backup servers, origin servers,
  server groups, transcode profiles, video files, video file details, cache data,
  and CDN reports.
- `Api` exposes gRPC `CdnMangerService` for video file lookup and signed HLS/MP4
  playback URL generation.
- `Api.Auth` validates CDN V5 URLs through
  `/v5/{jwtToken}/{descriptor}/{serverGroup}/{filePath}`.
- Uses SQL Server, Redis, RabbitMQ, Consul configuration, Sentry, Elasticsearch,
  EF Core, FluentFTP, FFMPEG/media analyzer gRPC, IP locator gRPC, and Edge
  Manager gRPC.
- Owns message contracts/consumers for create video file, subtitle add,
  normalize, transcode, upload to origin/backup/data centers, relocate, ready to
  serve, and transcoding error flows.
- Domain entities include video files, video file CDN status, transcode profiles,
  origin servers, backup servers, edges, server groups, CDN data centers, and
  server group assignments.
- Uses `neptune/grpc-contract` as a `Proto` submodule.

Inferred:

- Likely owns Anouk's `/cdn-manager-service` route prefix.
- `Internal.Api` is routed through the backoffice gateway for Anouk.
- `Api` gRPC is consumed by Scrat `Api.Public`, VAST public API, and playback-related
  backend services.
- `Api.Auth` is not used by nginx edge, nginx origin, or another auth-request
  layer.
- CDN Manager is a bridge between catalog video file records, transcoding,
  storage/origin placement, and playback delivery.

Validated by Masih:

- `Internal.Api` is reached through `/cdn-manager-service` in
  `neptune/backofficeapigateway`.
- Active production worker project is `Worker.Origin`.
- Active transcode queue is `neptune_cdn_manager_transcode_video_file`.
- Scrat video file relationship is `FileId` from `VideoContentFile`.
- VAST video URL relationship is `FileId` from `Advertisment`.
- CDN Manager has no automated test strategy; it is manually tested.

## Source-Code Findings: neptune/cdn-monitoring-manager

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Go gRPC service for CDN edge selection.
- Docker build produces a Linux binary and exposes gRPC port `50051`.
- Requires database environment variables for SQL Server connection.
- Exposes Edge Manager gRPC methods: `GetUrl`, `GetUrls`, `GetVast`, and
  `GetVasts`.
- Exposes monitoring-worker gRPC methods: `SyncEdgeInfo` and `GetEdgeInfo`.
- Keeps in-memory edge lists grouped by data center, use case/ISP, edge type,
  and internet price.
- Edge types are `hot`, `warm`, `cold`, and `archive`.
- Edge selection sorts candidate edges by active connections and rewrites URL
  hosts to `edge-<selected-domain>.filmnet.ir`.
- Connects to `Filmnet-Scrat` and `Neptune_CdnManager` databases.
- Reloads content temperature classification from `Filmnet-Scrat` every minute.
- Uses FilmNet/Scrat content, file, category, and subscription ticket data to
  classify content as hot/warm/cold/archive.
- Includes unit tests for content classification lookup and URL utilities.

Inferred:

- This is the Edge Manager gRPC service used by `neptune/cdn-manager`.
- It participates in signed HLS/MP4 playback URL generation and VAST URL
  generation.
- `filmnet-vod/edge-monitoring` sends edge active-connection data into
  `SyncEdgeInfo`.
- `GetVast` intentionally or currently routes through hot edges only.

Needs validation:

- Production service name; production calls are by IP.
- Data-center mapping for `DCIndex`.
- Whether content temperature rules are operationally approved heuristics.
- Whether `Neptune_CdnManager` database connection is still needed.
- Alerting behavior when no edge is available.

## Source-Code Findings: neptune/precache-manager

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Go HTTP service for CDN precache orchestration.
- Exposes `POST /precache`, `POST /api/v1/edge/status`, dashboard endpoints, and
  `GET /healthz`.
- Validates FilmNet content IDs and resolves primary video file IDs from
  `[Filmnet-Scrat].dbo.VideoContentFiles`.
- Polls `Neptune_CdnManager.dbo.Edges` every 10 seconds.
- Defaults target edges to active, healthy, non-deleted, parent/root `hot` edges.
- Calls CDN Manager gRPC `GetUrl` to retrieve signed HLS/M3U8 URLs.
- Calls edge `precache-agent` instances at
  `http://<edge-domain>:8081/api/v1/cache`.
- Returns `202 Accepted` before background edge precache calls complete.
- Sends one hot edge per data center first, waits a configured delay, then calls
  remaining target edges concurrently.
- Accepts edge cache status callbacks and persists status by `(agent_id, url)`
  to a JSON file.
- Includes unit tests for edge repository, handlers, and file status store.

Inferred:

- Manager/orchestrator side of the precache system.
- Paired with `neptune/precache-agent`, which performs edge-local cache
  work.
- Used for operational cache warming rather than direct customer-facing traffic.

Needs validation:

- Which edges run `precache-agent`.
- Canonical cache-type vocabulary.
- Status retention policy.

Validated by Masih:

- `neptune/precache-manager` is active in production.
- Humans and automation trigger `/precache`.
- There is no authentication/protection in front of the service today.
- Default target is hot edges.
- CDN Manager `GetUrl` static request fields should not be moved to
  configuration.
- Failed status uses Telegram alerting.

## Source-Code Findings: neptune/precache-agent

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Go HTTP agent for CDN edge cache warming.
- Exposes `GET /healthz` and `POST /api/v1/cache`.
- Default listen address is `:8081`.
- Requires `LOCAL_IP`; supports environment variables for manager URL, agent ID,
  listen address, heartbeat interval, retries, retry delay, download timeout,
  max concurrent downloads, and logging.
- Accepts cache requests with `url` plus `cache_type` or backward-compatible
  `type`.
- Supports cache types `mp4`, `m3u8`, and both.
- Returns `202 Accepted` before cache work completes.
- Reports edge status callbacks to `<MANAGER_URL>/edge/status`.
- Replaces source URL host with `LOCAL_IP` before downloads.
- Parses M3U8 playlists recursively and downloads `.ts`, `.m4s`, `.vtt`, and
  `.webvtt` resources.
- Extracts nested playlist URLs from HLS tag `URI` attributes.
- Derives MP4 URLs from FilmNet HLS URL patterns and warms those MP4 paths.
- Streams downloaded bytes to discard; the app does not persist media files
  itself.
- Includes downloader tests for retry behavior, URL parsing, subtitle and
  iframe playlist discovery, host replacement, and recursive-cycle handling.

Inferred:

- This is the edge-side worker paired with `neptune/precache-manager`.
- It likely warms nginx/CDN cache layers by issuing local edge HTTP GETs rather
  than acting as an independent persistent cache.
- It is likely owned operationally by CDN/DevOps/Infrastructure.

Needs validation:

- Which edge hosts or data centers run it.
- What `LOCAL_IP` should point to in the production edge stack.
- Authentication/network protection for `/api/v1/cache`.
- Whether heartbeat support should be enabled in `cmd/agent`.
- Whether retry status callbacks and `MAX_CONCURRENT_DOWNLOADS` should be wired
  into the active runtime.
- Canonical cache-type vocabulary between manager and agent.

## Source-Code Findings: neptune/grpc-contract

Status:

- Initial read-only source scan completed.
- Treat as confirmed from proto definitions unless marked as inferred or
  needing validation.

Confirmed:

- Shared `proto3` contract repository.
- Contains protobuf contracts for CDN Manager, Edge Manager, subscriptions,
  cinema online tickets, payment, VAST, notification SMS, video contents,
  widgets, user activity, customer/device management, watch stats, survey,
  media-file analyzer, code-check, shared tracking/UTM models, and about/info
  endpoints.
- Most proto files define C# namespaces, matching the .NET-heavy service
  ecosystem already found in source scans.
- `CdnManagerService` defines video-file lookup, signed playback URL generation,
  free playback URL generation, MP4 URL generation, subtitle/credit/duration
  metadata, internet-rate, cinema-online, expiration, and specific-use-case
  fields.
- `EdgeManager` defines playback and VAST URL rewrite methods.
- Subscription contracts define plan listing, discount/voucher validation,
  subscription creation, in-app/third-party subscription flows, active
  subscription checks, and subscription history.
- Cinema online contracts define ticket status, invoice, creation, in-app ticket
  purchase, ticket lookup, and transaction lookup.
- Payment contracts define active gateway lookup, payment request/transaction,
  store purchase registration, remaining subscription, and temporary token buy.
- User activity contracts cover ratings, bookmarks, and comments.
- Customer contracts cover customer/device lookup, get-or-add, tracking info,
  profile/avatar updates, push token updates, and app-version/update metadata.
- Watch-stat contracts cover watch position, watch list, continue-watch list,
  and continue-watch flag updates.
- Video-content contracts cover catalog lists, detail lookups, series/season/
  episode/bundle/cast data, client-facing cards, widgets, and catalog taxonomy.

Inferred:

- This is a shared dependency, not a deployable service.
- It is likely the canonical schema source for internal gRPC communication.
- `scrat/scrat` consumes it as a proto submodule under `Protos`.
- It confirms the platform has internal contract boundaries for playback URL
  generation, catalog/widgets, subscriptions/tickets, payments, ads,
  notifications, user activity, watch history, customer/device management,
  surveys, and media analysis.

Needs validation:

- Whether `develop` is the canonical production branch.
- Which repositories generate code directly from this repo.
- Which services implement and consume each proto service.
- Versioning and rollout policy for contract changes.
- Whether stale contracts remain for retired services.
- Ownership and approval process for proto changes.

## Source-Code Findings: neptune/user-activity

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 7` ASP.NET Core service for user activity features.
- Domains include content bookmarks, content ratings, and content comments.
- Uses SQL Server, EF Core migrations/DbContext, Dapper, stored procedures,
  Redis/RedLock, RabbitMQ publishers, Consul configuration, Sentry logging,
  MediatR, Swagger, and gRPC.
- Kestrel listens on separate configurable REST and gRPC ports.
- REST endpoints include `GET /__health`, `GET /__about/version`, and
  `content-comments` admin/moderation endpoints.
- Active gRPC services registered in `Startup` are `ContentBookmarkGrpcService`
  and `ContentRateGrpcService`.
- Bookmark gRPC supports create, delete, list, and existence checks.
- Rating gRPC supports set rate, get content rate, and get series rate.
- Comment gRPC and older Scrat-specific gRPC files exist but are commented out
  and not registered in the inspected startup path.
- Database sets include bookmarks, rates, comments, comment interactions, rate
  checkpoints, and rate averages.
- Stored procedures referenced include `SP_UpsertUserContentBookmark`,
  `SP_UpsertUserContentRate`, and `SP_CalculationRate`.
- Approved comments publish an `ApprovedCommentMessage` through RabbitMQ.
- Admin comment listing enriches comments with video-content titles through a
  configured video-content REST API.
- Background service classes exist for rate-average calculation and publishing
  changed rate averages, but no `AddHostedService` registration was found in the
  inspected `Startup`.
- No test project was found.

Inferred:

- Implements at least the bookmark and rating contracts from
  `neptune/grpc-contract`.
- Backs client-facing bookmark/favorite, rating/like/dislike, and comment
  moderation workflows.
- Mixed EF, Dapper, and stored-procedure paths likely reflect migration history
  or performance-sensitive activity paths.

Needs validation:

- Cleanup/rotation status for credential-looking values found in standalone
  `appsettings.json`.

Validated by Masih:

- `neptune/user-activity` is active in production from `prod`.
- Scrat `Api.Public` calls bookmark/rating gRPC APIs.
- REST comment API is not exposed through backoffice gateway/Anouk.
- Comment data comes from gRPC.
- `ContentCommentGrpcService` and Scrat-specific gRPC files are intentionally
  retired.
- Rate aggregation is handled by MSSQL stored procedure.
- Backend owns comment moderation policy, improper-word detection, and stored
  procedures.
- There is no automated test strategy.

## Source-Code Findings: neptune/notification-management

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 7` ASP.NET Core service for SMS notification management and delivery.
- Uses gRPC, REST, SQL Server, EF Core, Dapper, MediatR, Hangfire with SQL Server
  storage, Consul configuration, Sentry logging, Swagger, Mapster, and Hashids.
- Kestrel listens on separate configurable REST and gRPC ports.
- Active gRPC service is `NotificationGrpcService`, implementing `SmsService`
  from `neptune/grpc-contract`.
- gRPC methods support `SendByPattern` and client-streaming
  `BulkSendByPattern`.
- REST APIs manage notification patterns at `/notification-pattern`.
- `POST /InTrackSSP/send` accepts bulk SMS requests after validating a
  `ClientSecretKey` request header against configured clients.
- Notification patterns include title, text pattern, extracted `%ParameterName%`
  placeholders, and third-party provider references.
- SMS provider integrations include Atieh, Mediana, Kavenegar, KavenegarFree,
  and Asiatech.
- General pattern SMS delivery tries configured active providers in order and
  logs provider responses.
- Hangfire registers recurring job `sms-sender-job` for InTrack SSP delivery via
  Asiatech P2P bulk API.
- Persistence includes `NotificationLogs`, `NotificationPatterns`, and
  `InTrackMessages`.
- EF migrations are run at startup outside development.
- Test projects exist for domain and infrastructure; visible domain tests cover
  notification-pattern creation/validation.

Inferred:

- Implements the SMS notification contract consumed by Scrat `Api.Public`.
- Notification-pattern REST APIs are admin/backoffice-facing through Anouk.
- InTrack SSP is a separate bulk SMS intake/delivery workflow with shared-secret
  client authentication.

Needs validation:

- Cleanup/rotation status for credential-looking values found in standalone
  `appsettings.json`.

Validated by Masih:

- `neptune/notification-management` is active in production from `prod`.
- Scrat `Api.Public` consumes `SmsService.SendByPattern` and
  `BulkSendByPattern`.
- Anouk owns notification-pattern management.
- InTrack external marketing automation calls `/InTrackSSP/send`.
- Backend owns SMS provider configuration/failover.
- Active providers are Kavenegar and Asiatech.
- Hangfire dashboard is internal only.
- EF migrations intentionally run at startup in production.
- There is no automated test strategy for provider failover, Hangfire delivery,
  or gRPC streaming.

## Source-Code Findings: neptune/cdndasbord

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 9` ASP.NET Core API plus Blazor WebAssembly frontend.
- Appears to be a CDN dashboard/admin API for CDN edge operations and related
  CDN Manager data.
- Uses SQL Server, EF Core, ASP.NET Identity, JWT bearer authentication, Swagger,
  and MudBlazor.
- Main API project is `Src/Presentation/CDN.Dasbord.Api`.
- Frontend project exists under `Src/Presentation/CDN.Dasbord.Web`.
- Default API HTTP URL is configured as `http://0.0.0.0:5218`.
- Uses separate SQL Server connection strings for CDN data and Identity data.
- Controllers exist for auth, edges, CDN data centers, use-case types, origin
  servers, server groups, server group origin servers, transcode profiles, and
  transcode profile details.
- Active edge operations include filtering, create, batch create, update,
  active-status changes, edge-type changes, soft-delete/restore by selection,
  and delete.
- Edge model includes data center, active/healthy flags, health-check URL, stats
  URL, domain fields, edge type, internet price, use case, bandwidth, MP4/
  download domains, and parent/child relationships.
- Access and refresh tokens are hashed before storage in `UserTokens`.
- `EdgesController`, `CdnDataCentersController`, and `UseCaseTypesController`
  explicitly require the `Admin` role.
- Several service classes for origin/server-group/transcode-profile areas exist
  but currently throw `NotImplementedException`.
- Repository contains committed `bin/` and `obj/` build artifacts.
- No test project was found.

Inferred:

- Likely a CDN operations/admin dashboard candidate, not the core CDN Manager
  backend service.
- May be newer or experimental because it targets .NET 9 and has incomplete
  service implementations.
- Edge management is the most complete feature area in the inspected code.

Needs validation:

- Whether all non-auth controllers should require `Admin` authorization.
- Whether incomplete controller/service areas are intentionally exposed.
- Cleanup/rotation status for credential-looking values and JWT key in
  standalone `appsettings.json`.

Validated by Masih:

- `neptune/cdndasbord` is intentionally spelled this way.
- It is experimental, on `develop`, used by backend and DevOps, and does not
  replace Anouk CDN-manager screens.
- No endpoints are currently reachable in production.
- Separate Identity and CDN Manager databases are intentional.
- Committed `bin/` and `obj/` artifacts should be removed.
- There is no automated test strategy.

## Source-Code Findings: neptune/ga4worker

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- `.NET 9` project containing a GA4 Measurement Protocol service helper.
- `Ga4Service` can post event payloads to Google Analytics Measurement Protocol.
- Event payload model contains `client_id`, event name, and event parameters.
- Platform-specific configuration exists for `Secrets_API`, `Andorid_TV`, and
  `Andorid_Mobile`.
- `Program.cs` only creates and runs an empty ASP.NET Core web application.
- No controller, hosted service, queue consumer, endpoint, or DI registration
  for `Ga4Service` was found.
- No Dockerfile, CI/deployment file, or test project was found.

Inferred:

- Likely intended for backend/server-side GA4 event delivery.
- May be intended for API, Android TV, and Android Mobile event streams.
- Should be treated as a helper/stub until an active production runtime path is
  confirmed.

Validated by Masih:

- `neptune/ga4worker` is not used in any environment.

Needs validation:

- Which backend events should be sent to GA4.
- Whether `Andorid_*` configuration names are intentionally misspelled.
- GA4 secret management and cleanup/rotation status for values found in
  `appsettings.json`.
- Required retry, batching, rate-limit, and dead-letter behavior.

## Source-Code Findings: scrat/camila

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Next.js `11.x`, React `17.x`, TypeScript main FilmNet website.
- Uses server-side rendering for major public pages such as home and content
  detail pages.
- Uses Axios and SWR for API access and client-side data fetching.
- Docker runtime uses Node `14.16.1` and `pm2-runtime npm -- start`.
- Client API base URL is configured through `NEXT_PUBLIC_API_BASE_URL`.
- Server-side/public API base URL is configured through
  `NEXT_PUBLIC_API_BASE_URL_SSR`.
- API requests identify the platform as `Web` and include version/device/user/
  profile-related headers where available.
- Product surface includes home widgets, content details, categories, artists,
  playback, search, auth, profiles, user account pages, bookmarks, continue
  watching, history, subscriptions/packages, cinema online tickets, TV pairing,
  724 webview pages, static pages, and live stream pages.
- Playback uses `video.js`, supports HLS-style and MP4 playback URL flows,
  subtitles/VTT, trailer/primary playback, live-stream behavior, and VAST/VMAP
  ad integration when content configuration includes a VAST URL.
- Sentry and Google Tag Manager integrations are present.

Inferred:

- Camila consumes Scrat `Api.Public`.
- Subscription and cinema online flows likely reach `neptune/subscriptions`
  indirectly through backend/public API layers.
- Playback URL generation likely reaches CDN Manager through backend APIs
  rather than directly from the browser.

Validated by Masih:

- Camila serves both desktop/laptop and mobile browser traffic.
- Backend API owner is Scrat `Api.Public`.
- Camila is checked in nightly before production publishing.
- Browser support is broad.
- PWA support is believed to be active.
- VAST/VMAP ads are enabled through admin-panel configuration.

## Source-Code Findings: scrat/carla

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Next.js `11.x`, React `17.x`, TypeScript TV-oriented FilmNet website.
- Uses server-side rendering for home, search/content listing, content detail,
  category, and playback bootstrap pages.
- Uses Emotion, React Intl, SWR, Axios, SignalR, Bowser, XState, Zustand, and
  TV-oriented spatial navigation code.
- Uses a local `lib/v` player submodule that points to `neptune/v`; the submodule
  was not initialized locally during this scan.
- API requests identify the platform as `WebTv`.
- Device login payloads identify `platform: web_tv`.
- Product surface includes home widgets, search/content listing, categories,
  content details, cinema online, playback, QR login, OTP login fallback, user
  page, bookmarks, continue watching, history, package/ticket redirects, and TV
  app landing/download pages.
- QR login uses SignalR remote authentication and displays a QR code pointing to
  the main website TV pairing route.
- Playback requires an authorized user, supports primary/trailer modes, reports
  playback progress, and redirects to login/package/ticket flows on access
  errors.
- Source contains both `mp4` and `hls` playback paths. Primary playback defaults
  to `mp4` unless a valid `filmNetPlayerTechConfig` cookie selects `hls`; trailer
  playback defaults to `hls`.
- Docker runtime uses Node `14.16.1` and `pm2-runtime npm -- start`.
- GitLab CI includes shared Carla build/dockerize/deploy pipeline definitions.
- Sentry and Google Tag Manager integrations are present.

Inferred:

- Carla consumes the same public backend API family as Camila, with TV-specific
  `WebTv` platform behavior.
- Carla's QR login depends on Scrat WebSocket remote-authentication behavior
  plus Camila's `/tv/{code}` pairing page.
- Playback URL generation likely reaches CDN Manager through backend APIs
  rather than directly from the browser.

Validated by Masih:

- Carla is active in production at `tv.filmnet.ir`.
- It supports older and newer TV browsers/devices.
- HLS is currently turned off and production playback is MP4-only for older
  device compatibility.
- Scrat WebSocket owns the SignalR remote-authentication endpoint.
- The `neptune/v` player submodule is shared by Camila and Carla.

## Source-Code Findings: scrat/indra

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Gradle multi-module Android codebase for FilmNet mobile and Android TV
  clients.
- Modules include `app`, `tv`, `core`, `libraries:player`,
  `libraries:downloadmanager`, `libraries:ui`, and `libraries:messageview`.
- Uses Kotlin/Java, Android Navigation/Safe Args, Data Binding/View Binding,
  Retrofit, OkHttp, Gson, ExoPlayer, Room, WorkManager, Firebase
  Analytics/Messaging, Sentry Android, Metrix, Glide, and AndroidX Leanback for
  TV.
- `app` module builds the Android mobile app; observed FilmNet mobile flavor
  version is `1.11.30` with version code `3067`.
- `tv` module builds the Android TV app; observed FilmNet TV flavor version is
  `1.9.25` with version code `10083`.
- Server flavors exist for production/master, nightly, and stage.
- Mobile API requests use platform header value `Android`; TV API requests use
  platform header value `AndroidTv`.
- Requests include store, client identifier, build number, version number,
  device ID, user ID, authorization, and profile-token headers when available.
- Mobile app includes offline viewing/download flows backed by Room,
  WorkManager, notification, download manager, and offline player code.
- Mobile and TV apps include Firebase Messaging services, Sentry initialization,
  and Metrix analytics.
- Mobile store flavors include `noStore`, `googlePlay`, `cafeBazaar`, `myket`,
  and `huawei`; TV store flavors include `noStore`, `gPlus`, `googlePlay`,
  `cafeBazaar`, `charkhoneh`, `myket`, `samElectronic`, `huawei`, and `huma`.

Inferred:

- Indra currently owns the active/native Android mobile and Android TV clients.
- The mobile app is the source-confirmed implementation for offline viewing.
- Android TV native app may overlap product surface with `scrat/carla`, but uses
  native Android TV rather than browser TV.
- The Android apps consume the same public backend API family as the web clients
  with platform-specific headers.

Validated by Masih:

- `scrat/indra` is active for now, and KMP is planned as its replacement.
- Active store/release flavors include Cafe Bazaar, Myket, Huma/Homa, gPlus,
  SamElectronic, Huawei, and Netbox.
- Store identity is represented in backend API headers through the `Store`
  value.
- Each store variant has its own store-purchase mechanism.
- Releases are manually exported and uploaded to stores and the website.
- Supported Android/Android TV OS policy is Android 6 and above.

Needs validation:

- Active package names for each store.
- Backend ownership for each API domain consumed by the apps.
- Official release, signing, and approval process.
- Supported Android/Android TV OS and device matrix.
- Whether Sentry default PII collection is intentionally enabled.
- Secret cleanup/rotation status for checked-in credential-looking values.

## Source-Code Findings: github/benjimkh/Filmnet-KMP

Status:

- Initial read-only source scan completed on the GitHub `main` branch.
- Treat as confirmed from code unless marked as inferred or needing validation.
- This replaces the earlier incorrect `filmnet-v2/filmnet-mobile-kmp` GitLab
  placeholder for KMP implementation details.

Confirmed:

- Kotlin Multiplatform repository for the FilmNet client rewrite.
- App modules include Android mobile, Android TV, iOS, tvOS, and web/WASM.
- Android mobile package namespace/application ID is `ir.filmnet`.
- Android TV package namespace/application ID is `ir.filmnet.tv`.
- Core shared modules include models, network, storage, session, auth,
  validation, localization, accessibility, analytics, image cache, player, and
  download.
- Feature modules include home, category, category detail, artist detail, user
  activity, search, video content detail, and bookmark.
- Design-system modules include theme, typography, spacing, icons, and
  components.
- Uses Kotlin `2.2.20`, Compose Multiplatform `1.9.0`, Android Gradle Plugin
  `8.11.2`, compile SDK `36`, min SDK `24`, and target SDK `36`.
- Uses Ktor, Koin, Kotlin serialization/coroutines/datetime, Media3/ExoPlayer,
  AndroidX, Lottie, LeakCanary, and Detekt.
- iOS app is SwiftUI-based and integrates shared Kotlin code through the KMP
  shared framework.
- Android and iOS VAST player packages are present.
- API environments include production `https://filmnet.ir/api-v2` and nightly
  `https://api-public.fnightly.com`.
- Shared client headers include platform, store, client identifier, build
  number, version number, device ID, user ID, authorization, profile token, and
  profile ID.
- Android mobile has production and staging API flavors.
- GitHub Actions runs Detekt on pull requests and pushes to `main`.
- Release distribution scripts build Android AAB/APK artifacts and can
  optionally export an iOS IPA on macOS.

Inferred:

- KMP is the intended replacement path for `scrat/indra` Android/Android TV and
  the legacy iOS app.
- The Android KMP artifact strategy may need to map current store-specific
  Indra behavior to either true Gradle flavors or store-named artifact copies.
- tvOS and web/WASM are present in source but may be experimental until product
  and release ownership confirm production intent.

Needs validation:

- Production readiness and replacement timeline for Android mobile, Android TV,
  and legacy iOS.
- Feature parity status versus Indra, Camila, Carla, and the current iOS app.
- Final App Store/TestFlight process and signing ownership.
- Final Android market/store flavor and upload process.
- Whether KMP offline viewing uses DRM, encryption, or local protected storage.
- Production observability stack: Sentry, Firebase, Metrix, or another standard.
- Whether checked-in scratch curl/example files and token-prefix logs need
  cleanup before production use.

## Source-Code Findings: scrat/recommendation-system

Status:

- Initial read-only source scan completed.
- Treat as confirmed from code unless marked as inferred or needing validation.

Confirmed:

- Small Python batch-script style content recommendation/similarity repository.
- No web API, Dockerfile, CI file, deployment manifest, or service wrapper was
  found.
- `similarity.py` appears to be the most complete/current script because it
  contains the daily scheduler and the fullest feature set.
- Reads Filmnet-Scrat SQL Server content, category, person, and person-role data.
- Uses `HooshvareLab/bert-fa-zwnj-base` for Persian summary embeddings.
- Uses TF-IDF, Truncated SVD, nearest-neighbor search, and cosine-similarity
  style scoring over title, summary, year, type, country, genre, type/category,
  actor, director, producer, writer, and other person-role features.
- Computes additional similarity fields for age restriction, exclusivity, and
  cinema-online matching.
- Inserts rows into SQL Server table `dbo.VideoContentsSimilarity`.
- Upserts similarity documents into Elasticsearch index
  `video-contents-similarity`.
- `similarity.py` schedules `main()` daily at `03:00` using an in-process
  scheduler.

Inferred:

- Generates similar-content data for Scrat consumption.
- Scrat `Api.Public` consumes the Elasticsearch recommendation output.

Needs validation:

- Recommendation quality ownership, feature-weight approval, refresh SLA, and
  failure-alerting policy.
- Cleanup/rotation status for hardcoded credential-looking values and internal
  hosts in source.
- Required dependency list, tests, evaluation metrics, and deployment wrapper.

Validated by Masih:

- `scrat/recommendation-system` is active in production.
- It has a gRPC endpoint.
- It runs as a daily Python script.
- Scrat `Api.Public` consumes `dbo.VideoContentsSimilarity` and/or
  `video-contents-similarity`.
- Elasticsearch should remain the recommendation output.
- There are currently no refresh SLA/failure alerts, automated tests, or
  offline evaluation metrics.
