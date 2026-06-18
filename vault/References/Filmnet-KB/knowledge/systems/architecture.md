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
  - "architecture"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/architecture.md
source_sha: 4091dd2c2f3b4d9e5b692c4666c1cead99b28847f20248661bfd5fd2cefe37c6
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Architecture

This file is the organized architecture source of truth.

The current root-level `architecture.md` is still available as the working
architecture document. As the knowledge base matures, validated sections should
be moved or mirrored here.

## Confirmed Architecture Facts

- FilmNet is an OTT / VOD streaming platform.
- Backend architecture is microservices: backend applications communicate with
  each other through gRPC contracts from `neptune/grpc-contract`, while clients
  call REST APIs exposed by public-facing services.
- `scrat/scrat` `Api.Public` is the main client-facing backend/gateway used by
  web, TV web, Android, Android TV, and iOS clients.
- Most backend services have their own database. FilmNet primarily uses MSSQL,
  Elasticsearch as level-1 caching/search for video content, and Redis as
  level-2 caching.
- Delivery architecture includes CDN delivery.
- Edge layer uses nginx.
- Shield layer uses Apache Traffic Server.
- Origin layer uses nginx origins.
- Playback delivery includes HLS and MP4.
- Playback JWT authorization is not currently used in production.
- Player layer includes video.js.
- Video processing uses nginx-vod / kaltura module.
- Infrastructure includes storage and datacenter operations.
- Business model includes subscriptions and premier/ISP data arrangements where
  some ISP customers can watch without a FilmNet subscription at full internet
  rate. Active ISP arrangements include Irancell, MCI, TCI, Mobinnet, and
  Rightel.
- Camila is the full FilmNet website at https://filmnet.ir.
- `scrat/camila` is a Next.js 11 / React 17 / TypeScript implementation of the
  main FilmNet website, with SSR public pages, browser playback, search,
  profile/account, subscription/package, cinema online ticket, TV pairing, and
  static/support pages.
- `scrat/camila` uses `video.js` for browser playback and contains HLS-style,
  MP4, subtitle/VTT, live-stream, and VAST/VMAP integration paths.
- Carla is a simpler TV-oriented website with MP4-only playback in production.
- `scrat/carla` is a Next.js 11 / React 17 / TypeScript TV-oriented website with
  SSR pages, `WebTv` platform API calls, spatial-navigation/D-pad UI, QR login,
  content browsing/search, user pages, cinema online, and playback flows.
- `scrat/carla` source contains both MP4 and HLS playback paths, but HLS is
  currently disabled to keep compatibility with older TV devices.
- Android app supports mobile/tablet, offline viewing, notifications, and
  in-app update.
- Android TV app supports TV and Android box devices.
- `scrat/indra` is a Gradle multi-module Android codebase containing both the
  FilmNet Android mobile app and Android TV app, plus shared core, player,
  download manager, UI, and message-view libraries.
- `scrat/indra` mobile and TV clients call public backend APIs with platform
  headers `Android` and `AndroidTv` respectively.
- `scrat/indra` mobile contains the source-confirmed offline viewing/download
  implementation using Room, WorkManager, notifications, a download manager, and
  offline player screens.
- iOS has a legacy codebase and a near-finished KMP rewrite.
- The real KMP implementation source is
  `git@github.com:benjimkh/Filmnet-KMP.git`; the earlier
  `filmnet-v2/filmnet-mobile-kmp` GitLab repository was only a placeholder and
  should not be used for KMP architecture facts.
- `github/benjimkh/Filmnet-KMP` is a Kotlin Multiplatform repository with
  Android mobile, Android TV, iOS SwiftUI, tvOS, and web/WASM app targets.
- The KMP shared layer includes core modules for models, network, storage,
  session, auth, validation, localization, accessibility, analytics, image
  cache, player, and download.
- KMP feature modules include home, category, category detail, artist detail,
  user activity, search, video content detail, and bookmark.
- KMP app targets use Ktor, Koin, Compose Multiplatform, Media3/ExoPlayer on
  Android, AVPlayer-oriented iOS player code, and Android/iOS VAST player
  packages.
- KMP clients target production `https://filmnet.ir/api-v2` and nightly
  `https://api-public.fnightly.com` API environments through shared API
  environment configuration.
- `scrat/scrat` is a .NET 7 backend solution with public API, internal API,
  WebSocket, HLS key authorization, Elasticsearch synchronizer, async job
  runner, and cron job runner deployables.
- Active production use centers on `Api.Public`, `Api.Internal`, WebSocket, and
  synchronizer paths. `HlsKeyAuthorization`, `AsyncJob.Runner`, and
  `CronJob.Runner` are not used.
- `scrat/scrat` uses SQL Server, Elasticsearch, Redis, RabbitMQ, gRPC, Sentry,
  and health checks.
- `neptune/backofficeapigateway` is a .NET 7 Ocelot backoffice API gateway plus
  ACL/auth service.
- `neptune/backofficeapigateway` is the production service behind
  `https://api-v3.scratnet.com` for Anouk. The
  `https://backoffice-gateway.fnightly.com` domain is not used.
- Backoffice gateway route configuration is managed in nightly Consul and in a
  production ConfigMap.
- `Authentication.Api` is deployed separately from the gateway. Its ACL service
  is the source of truth for Anouk permissions. Anil has separate auth.
- `neptune/backofficeapigateway` uses SQL Server, Redis, Consul configuration,
  Sentry, Ocelot, JWT resource-based route authorization, and Swagger-driven ACL
  resource synchronization.
- `neptune/subscriptions` is a subscription/payment/cinema online ticketing
  service with public gRPC APIs, internal REST admin APIs, payment callback web
  endpoints, and RabbitMQ worker consumers.
- `neptune/subscriptions` stores user subscription state in the
  `Neptune_subscription` database/table area and calculates subscription,
  entitlement, and playback authorization state for Scrat through gRPC.
- Active payment gateways include Saman, Vandar, Tara, Digipay, Mellat,
  Ozonpay, and Snappay. Saman is in `neptune/subscriptions`; other gateways are
  in `filmnet-vod/payment`.
- Cafe Bazaar and Myket in-app purchase support is active.
- `neptune/subscriptions` uses SQL Server, Elasticsearch, Redis, RabbitMQ,
  Consul configuration, Sentry, SMS notification gRPC, and payment/in-app
  purchase integrations.
- `neptune/vast` is a VAST/VMAP advertising service with internal admin REST
  APIs, public VAST REST/gRPC APIs, impression tracking, and worker-side
  campaign expiration jobs.
- VAST public production hostname is `vast2.filmnet.ir`. Scrat `Api.Public`
  calls VAST; ad enablement is configurable per ad from Anouk. Active targeting
  filters include content, IP, ISP, platform, and content tag.
- `neptune/vast` uses SQL Server, Elasticsearch, Redis, RabbitMQ, Consul
  configuration, Sentry, CDN manager integration, DeviceDetector.NET, and Quartz.
- `neptune/cdn-manager` is a CDN/video-file/transcoding and playback URL
  management service with internal admin REST APIs, gRPC playback/video-file APIs,
  CDN auth URL validation, and worker-side transcode/upload/stat flows.
- CDN Manager is called directly by Scrat `Api.Public` and VAST public APIs.
  `Api.Auth` is not used by the nginx edge/origin auth-request layer.
- Active CDN Manager worker project is `Worker.Origin`; active transcode queue
  is `neptune_cdn_manager_transcode_video_file`.
- CDN Manager maps Scrat video content files by `FileId` from
  `VideoContentFile`, and VAST advertisements by `FileId` from
  `Advertisment`.
- Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager and transcoder-related
  backend work.
- `neptune/cdn-manager` uses SQL Server, Redis, RabbitMQ, Consul configuration,
  Sentry, Elasticsearch, FTP/origin storage, media analyzer gRPC, IP locator gRPC,
  and Edge Manager gRPC.
- `neptune/cdn-monitoring-manager` is a Go Edge Manager / CDN edge-selection
  service that receives edge monitoring data over gRPC and rewrites playback/VAST
  URLs to selected `edge-*.filmnet.ir` domains.
- Edge Manager is called by IP. Edge monitoring workers send active connection
  data every second. Active data centers are Asiatech and TCI.
- CDN content temperature rules: exclusive content is hot, older exclusive
  content is warm, other new content is cold, and all other content is archive.
- VAST routing intentionally uses hot edges.
- `neptune/cdn-monitoring-manager` uses SQL Server content classification data,
  in-memory edge state, and gRPC APIs for CDN Manager and monitoring workers.
- `neptune/precache-manager` is a Go HTTP service that orchestrates CDN
  precaching by resolving content IDs, requesting signed URLs from CDN Manager,
  calling edge precache agents, and tracking edge cache status callbacks.
- `neptune/precache-manager` is active in production. Humans and automation can
  trigger `/precache`; the entrypoint currently has no authentication. Default
  precache target is hot edges, and failed status uses Telegram alerting.
- `neptune/precache-agent` is a Go HTTP agent intended to run on CDN edge
  servers; it accepts cache-warming commands, fetches HLS/MP4 resources through
  the edge-local path, and reports status back to `neptune/precache-manager`.
- `neptune/grpc-contract` is a shared protobuf/gRPC contract repository covering
  CDN playback URLs, edge URL rewriting, subscriptions, cinema online tickets,
  payments, VAST, notification SMS, video contents, widgets, user activity,
  customer/device management, watch stats, surveys, media analysis, and shared
  tracking metadata.
- `neptune/grpc-contract` has a `prod` branch for production consumers. Code is
  generated on build. Scrat, subscriptions, payment, CDN Manager, VAST,
  user-activity, and WatchStat API generate from it. Backend team approval is
  required for shared contract changes.
- `neptune/user-activity` is a .NET 7 service for content bookmarks, content
  ratings, and content comments; it exposes REST comment moderation endpoints
  and active gRPC services for bookmarks and ratings.
- `neptune/user-activity` is active in production from `prod`. Scrat
  `Api.Public` calls bookmark/rating gRPC APIs. Comment gRPC is the active
  comment data path; older `ContentCommentGrpcService` and Scrat-specific gRPC
  files are intentionally retired. Rate aggregation is handled through MSSQL
  stored procedures.
- `neptune/notification-management` is a .NET 7 SMS notification service with
  notification-pattern management, a gRPC `SmsService`, provider integrations,
  and Hangfire-backed InTrack SSP bulk SMS delivery.
- `neptune/notification-management` is active in production from `prod`.
  Scrat `Api.Public` consumes SMS gRPC services. Anouk owns notification-pattern
  management. Active SMS providers are Kavenegar and Asiatech. Hangfire is
  internal only and EF migrations intentionally run at startup.
- `neptune/cdndasbord` is a .NET 9 CDN dashboard/API candidate for edge
  operations and related CDN Manager data, with a Blazor frontend and JWT/
  Identity-based admin authentication.
- `neptune/cdndasbord` is intentionally spelled that way. It is experimental,
  on `develop`, used by backend and DevOps, and does not replace Anouk CDN
  Manager screens.
- `neptune/ga4worker` is a .NET 9 GA4 Measurement Protocol helper/stub; code can
  build GA4 event payloads, but no active worker, endpoint, queue consumer, or
  DI registration was found in the inspected source.
- `neptune/ga4worker` is not used in any environment.
- `scrat/recommendation-system` is a Python batch-script style content
  similarity job that reads Filmnet-Scrat catalog/person/category data and writes
  similar-content results to SQL Server and Elasticsearch.
- `scrat/recommendation-system` is active in production, runs daily, exposes a
  gRPC endpoint, and Scrat `Api.Public` consumes recommendation output from
  Elasticsearch.
- `filmnet-vod/payment` is a production-branch payment platform repository with
  REST/web callback surfaces, a gRPC payment API, PSP clients, direct-debit
  flows, store purchase handling, Redis/RabbitMQ/SQL Server dependencies, and
  additional `prod` configuration around gift subscription, SSO subscription,
  and subscription campaign SMS behavior.
- `filmnet-vod/filmnet.vod.subscription` is a .NET 7 REST/JWT subscription
  facade over Neptune subscription gRPC. The `prod` branch includes V1 and V2
  controllers, with V2 as the clearer documented public surface.
- `filmnet-vod/filmnet.vod.subscription` is active in production for external
  third-party access to subscription plans, including partners such as Netbox.
- Kamran Abdi owns the payment and subscription domains.
- `filmnet-vod/iplocator` is a .NET IP locator service for ISP range management
  and IP-to-ISP/access-context lookups.
- Scrat `Api.Public` consumes `filmnet-vod/iplocator`; it is used for both
  ISP/internet-price/access context and geo/access restrictions.
- `filmnet-vod/thirdpartydataservice` is a .NET third-party data export API for
  catalog/content data with signed CDN URLs.
- `filmnet-vod/thirdpartydataservice` is used by the web product for sitemap
  generation and by Rubika for non-exclusive content export.
- `filmnet-vod/watchstat` is a WatchStat gRPC/REST API for resume playback,
  watched-content lists, continue-watch behavior, and supplier watch reports.
- `filmnet-vod/watchstat` currently uses only `Filmnet.VOD.WatchStat.Api`; it
  is the canonical gRPC read service for resume/watch-history data consumed by
  Scrat `Api.Public`. Playback workers in `filmnet-vod/filmnetvodtools` write
  rows consumed by WatchStat.
- `filmnet-vod/edge-monitoring` is a .NET CDN edge monitoring dashboard/worker
  that reads CDN Manager edge/use-case data, polls edge stats URLs, writes
  optional Influx metrics, and can sync live edge state to Edge Manager over
  gRPC.
- `filmnet-vod/edge-monitoring` is active in production, runs in Asiatech and
  TCI data centers, is internal-only, and syncs to the Edge Manager
  application.
- `filmnet-vod/intrack-worker` is a .NET worker that syncs FilmNet users,
  subscriptions, payment/ticket transactions, and playback events to the
  external InTrack API.
- `filmnet-vod/intrack-worker` is active in production. Backend sends data and
  marketing uses it. Failed syncs retry endlessly until receiving HTTP 200;
  there are currently no alerts.
- `filmnet-vod/bulkactions` is a manual .NET console tool for bulk catalog/CDN
  operations such as Kids Day free-content toggling, CDN/video-file analysis,
  and MP4 download helpers.
- `filmnet-vod/bulkactions` is still used for production operations, run
  manually with manual review before execution.
- `filmnet-v2/custom-landing` is a Next.js campaign/festival registration
  frontend with OTP verification and participant-code display.
- `filmnet-v2/filmnet-admin-panel` is a Next.js App Router admin frontend for
  identity/RBAC, CMS, assets, payments, IPO/order flows, localization, KYC,
  email logs/templates, and system jobs.
- `filmnet-v2/filmnet-admin-panel` is intended to become the unified admin
  panel that replaces Anil and Anouk. The new admin backend is owned by Mohammad
  Allah Verdi ("Mohammad CDN").
- `filmnet-v2/filmnet-admin-panel` is under development. Its current
  IPO/assets/token modules and audit logging model were copied from another
  project and are expected to change.
- `filmnet-vod/admin-panel` and `filmnet-vod/iplocator-panel` are under
  development.
- KMP is the planned replacement path for Android, Android TV, and iOS; the
  legacy iOS app will be replaced once KMP is complete. tvOS and web/WASM code
  exist in the repo, but production intent still needs validation.

## Architecture Areas Needing Validation

- exact database ownership by service/domain
- packager ownership
- payment/subscription source-of-truth boundary across the services owned by
  Kamran Abdi
- automated observability beyond `/__about/version`
- client feature parity across web, TV, Android, Android TV, and iOS
- KMP production readiness, store/App Store release ownership, observability,
  and migration plan from Indra/legacy iOS
- official production topology for `scrat/scrat` deployables
- source of truth for subscription data across Neptune and Scrat-era systems
- cache invalidation/runbook details beyond file-path invalidation
- exact deployment topology and protection model for `neptune/precache-agent`
- exact deployment topology and protection model for `neptune/precache-agent`
- cache semantics for `neptune/precache-agent`: which CDN/cache layer is warmed
  by `LOCAL_IP`, and how completion should be verified
- mapping of each `neptune/grpc-contract` proto service to its production
  implementation and consumers
- authorization coverage and incomplete endpoint handling in CDN dashboard
- GA4 future ownership, event taxonomy, retry behavior, and secret management if
  the service is revived
- runtime/source-of-truth boundary between `neptune/subscriptions`,
  `filmnet-vod/payment`, and `filmnet-vod/filmnet.vod.subscription`
- third-party data export contract/versioning policy and signed URL security
  model
- InTrack data freshness SLA and alerting expectations
- approval and runbook policy for manual production use of
  `filmnet-vod/bulkactions`
- final backend repo/API boundary for the new unified admin panel
