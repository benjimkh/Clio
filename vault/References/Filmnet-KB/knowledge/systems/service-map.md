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
  - "service-map"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/service-map.md
source_sha: f96ec199ea544c2de62ccf860725066550fcfcf3910b799dd10c21d8a3de8d2c
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Service Map

## Purpose

This map gives a source-backed view of FilmNet systems, service boundaries,
dependencies, and validation gaps. It is not a final production topology yet.
Use it as the starting point for product specs, engineering impact analysis,
agent workflows, and human approval routing.

## Reading Rules

- Confirmed means observed in source code or directly provided by Farzan.
- Masih-provided answers in `knowledge/questions/open-questions.md` are treated
  as validated team knowledge unless marked uncertain.
- Inferred means likely based on naming, code structure, and integrations.
- Needs validation means the engineering team should confirm production routing,
  ownership, deployment, or source-of-truth behavior.
- Secret values must never be copied into this file.

## High-Level Platform Map

```mermaid
flowchart LR
  subgraph Clients["Client Products"]
    Camila["Camila Web\nscrat/camila"]
    Carla["Carla TV Web\nscrat/carla"]
    Android["Android + Android TV\nscrat/indra"]
    IOS["KMP Mobile\nGitHub benjimkh/Filmnet-KMP"]
    Landing["Campaign Landing\nfilmnet-v2/custom-landing"]
    Bot["Bale Bot\nfilmnet-vod/filmnet-bot"]
  end

  subgraph PublicApi["Public / Client API Layer"]
    Scrat["Core Backend\nscrat/scrat"]
    Payment["Payment Platform\nfilmnet-vod/payment"]
    SubFacade["Subscription Facade\nfilmnet-vod/filmnet.vod.subscription"]
  end

  subgraph Backoffice["Admin / Backoffice"]
    Anil["Anil\nscrat/anil"]
    Anouk["Anouk\nneptune/anouk"]
    Gateway["Backoffice Gateway + ACL\nneptune/backofficeapigateway"]
    V2Admin["V2 Admin Panel\nfilmnet-v2/filmnet-admin-panel"]
    NewAdminBackend["New Admin Backend\nowner: Mohammad CDN\nrepo/API TBD"]
  end

  subgraph DomainServices["Domain Services"]
    Subscriptions["Subscriptions\nneptune/subscriptions"]
    CDNManager["CDN Manager\nneptune/cdn-manager"]
    VAST["VAST Ads\nneptune/vast"]
    UserActivity["User Activity\nneptune/user-activity"]
    Notification["Notification/SMS\nneptune/notification-management"]
    WatchStat["WatchStat\nfilmnet-vod/watchstat"]
    IPLocator["IP Locator\nfilmnet-vod/iplocator"]
    ThirdParty["Third-Party Data\nfilmnet-vod/thirdpartydataservice"]
  end

  subgraph Delivery["Streaming / CDN"]
    EdgeManager["Edge Manager\nneptune/cdn-monitoring-manager"]
    EdgeMonitoring["Edge Monitoring\nfilmnet-vod/edge-monitoring"]
    PrecacheManager["Precache Manager\nneptune/precache-manager"]
    PrecacheAgent["Precache Agent\nneptune/precache-agent"]
    CDN["nginx edge / ATS shield / nginx origin"]
  end

  subgraph Analytics["Analytics / Data"]
    Recommendation["Recommendation\nscrat/recommendation-system"]
    InTrack["InTrack Sync\nfilmnet-vod/intrack-worker"]
    GA4["GA4 Worker\nneptune/ga4worker\nnot active"]
    FilmnetWorker["FilmnetMessageWorkerService\nfilmnet-vod/filmnetvodtools"]
  end

  Camila --> Scrat
  Carla --> Scrat
  Android --> Scrat
  IOS --> Scrat
  Landing --> Scrat
  Bot --> Scrat

  Scrat --> Payment
  Scrat --> Subscriptions
  Scrat --> CDNManager
  Scrat --> VAST
  Scrat --> UserActivity
  Scrat --> WatchStat
  Scrat --> IPLocator

  Payment --> Subscriptions
  SubFacade --> Subscriptions
  Anil --> Scrat
  Anouk --> Gateway
  Gateway --> Subscriptions
  Gateway --> CDNManager
  Gateway --> VAST
  Gateway --> UserActivity
  V2Admin --> NewAdminBackend
  NewAdminBackend -. "exact service links TBD" .-> PublicApi

  CDNManager --> EdgeManager
  EdgeMonitoring --> EdgeManager
  EdgeMonitoring --> CDNManager
  PrecacheManager --> CDNManager
  PrecacheManager --> PrecacheAgent
  PrecacheAgent --> CDN
  CDNManager --> CDN

  WatchStat --> Scrat
  FilmnetWorker --> WatchStat
  FilmnetWorker --> Scrat
  WatchStat --> CDNManager
  WatchStat --> Subscriptions
  ThirdParty --> CDNManager
  InTrack --> Scrat
  InTrack --> Payment
  InTrack --> WatchStat
  Recommendation --> Scrat
```

## Domain Map

| Domain | Primary Systems | Supporting Systems | Status |
|---|---|---|---|
| Core public/client API | `scrat/scrat` | `neptune/grpc-contract` | Confirmed; Scrat `Api.Public` is consumed by all clients |
| Catalog/content metadata | `scrat/scrat`, `scrat/anil` | Elasticsearch/Searchia, Anouk for newer operational modules, `filmnet-vod/bulkactions` | Confirmed; Scrat owns auth/profile/catalog and Searchia is active primary search |
| Content publishing/transcode | `neptune/cdn-manager`, Anouk, Anil | origin servers, CDN/origin/storage | Confirmed; CDN Manager owns transcode lifecycle; active worker is `Worker.Origin` |
| Playback URL/auth | `scrat/scrat`, `neptune/cdn-manager` | Edge Manager, VAST, WatchStat | Confirmed; playback JWT and CDN Manager `Api.Auth` are not currently used |
| Streaming delivery/CDN | `neptune/cdn-manager`, `neptune/cdn-monitoring-manager` | `filmnet-vod/edge-monitoring`, precache services, CDN infra | Confirmed; DevOps owns edge/origin/server-group changes |
| Precache/cache warming | `neptune/precache-manager`, `neptune/precache-agent` | CDN Manager, hot edges, Telegram alerting | Confirmed active; `/precache` is triggered by humans/automation and currently unauthenticated |
| Subscription/entitlement | `neptune/subscriptions` | `filmnet-vod/filmnet.vod.subscription`, `scrat/scrat`, `filmnet-vod/payment` | Confirmed; user subscription state lives in Neptune subscription DB/table area |
| Payment/provider callbacks | `filmnet-vod/payment`, `neptune/subscriptions` | PSP clients, Redis, RabbitMQ, SQL Server | Confirmed; Saman in subscriptions, other gateways in payment |
| Cinema online tickets | `neptune/subscriptions`, `scrat/scrat` | payment systems, Anouk/Anil | Confirmed; purchase notifications are active |
| VAST/advertising | `neptune/vast` | CDN Manager, players, Anouk, Scrat `Api.Public` | Confirmed; public hostname is `vast2.filmnet.ir`; targeting supports content/IP/ISP/platform/tag |
| User activity | `neptune/user-activity` | `scrat/scrat`, Anouk | Confirmed active; Scrat calls bookmark/rating/comment gRPC paths |
| Watch/resume/history | `filmnet-vod/watchstat` | `scrat/scrat`, `FilmnetMessageWorkerService` | Confirmed; WatchStat API is canonical read service and playback worker writes consumed rows |
| Notifications/SMS | `neptune/notification-management` | Kavenegar, Asiatech, Hangfire, InTrack SSP | Confirmed active; Anouk owns notification-pattern management |
| IP/ISP/access context | `filmnet-vod/iplocator` | Scrat | Confirmed; used for ISP/internet-price/access context and geo/access restrictions |
| Third-party catalog export | `filmnet-vod/thirdpartydataservice` | Scrat/catalog data, CDN URL/signing path | Confirmed; used by web sitemap and Rubika non-exclusive content export |
| Recommendation | `scrat/recommendation-system` | Scrat `Api.Public`, Elasticsearch | Confirmed active; daily Python job and gRPC endpoint |
| Product/customer analytics | `filmnet-vod/intrack-worker`, GA4/InTrack events, Metabase | WatchStat, payment, Scrat, Firebase/Metrix/Sentry | Confirmed; `neptune/ga4worker` is not active |
| Backoffice gateway/ACL | `neptune/backofficeapigateway` | Anouk, downstream Swagger resources | Confirmed; backs `https://api-v3.scratnet.com`; route map in nightly Consul/prod ConfigMap |
| Admin panels | Anouk, Anil, V2 Admin | Backoffice gateway, Scrat internal API, new admin backend TBD | Current multiple surfaces; fresh unified admin panel is under development |
| Manual operations | `filmnet-vod/bulkactions` | Scrat DB, CDN Manager DB | Confirmed; high-risk production controls needed |

## Service Inventory

### Core And Client-Facing

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `scrat/scrat` | .NET backend solution | Public API for all clients, Anil internal API, WebSocket, synchronizer | SQL Server, Elasticsearch/Searchia, Redis, RabbitMQ, gRPC services | Critical | HLS key auth, async job runner, and cron job runner are not used |
| `scrat/camila` | Next.js web frontend | Full FilmNet website for desktop/laptop and mobile browser | Scrat `Api.Public`, video.js, Sentry/GTM configs | High | HLS-capable browser product; supports broad browsers |
| `scrat/carla` | Next.js TV web frontend | TV-oriented browser experience | Scrat `Api.Public`, spatial navigation, shared player submodule | High | Production playback is MP4-only; HLS is disabled for older TV compatibility |
| `scrat/indra` | Android multi-module app | Android mobile and Android TV clients | Scrat `Api.Public`, ExoPlayer, Room, WorkManager, Firebase, Sentry, Metrix | High | Active source today; KMP will replace it later |
| `github/benjimkh/Filmnet-KMP` | Kotlin Multiplatform client repo | Planned replacement for Android mobile, Android TV, and iOS, with candidate tvOS/web targets | Scrat `Api.Public`, Ktor/Koin shared core, Media3/ExoPlayer, AVPlayer, VAST packages | Future critical | Real source found on GitHub; replaces earlier GitLab placeholder |
| `filmnet-v2/custom-landing` | Next.js frontend | Campaign/festival OTP registration | `/festival/*` API, cookies | Medium | Campaign lifecycle and backend owner need validation |
| `filmnet-vod/filmnet-bot` | .NET bot/web app | Bale bot entrypoint/contact capture | Bale API, FilmNet web app link | Medium | Production use and owner need validation |

### Admin / Backoffice

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `scrat/anil` | React admin frontend | Legacy/admin catalog, widgets, reports, payments/subscriptions views | Scrat internal API | High | Active modules and migration status need validation |
| `neptune/anouk` | React/Vite admin frontend | Newer backoffice for video files, subscriptions, VAST, reports, ACL | Backoffice gateway, service prefixes | High | Production module list and route ownership need validation |
| `neptune/backofficeapigateway` | .NET Ocelot gateway + ACL | Backoffice routing, auth, ACL resources | SQL Server, Redis, Consul, downstream Swagger | Critical | Production route map source needs validation |
| `filmnet-v2/filmnet-admin-panel` | Next.js admin frontend | Fresh unified admin panel under development | New admin backend API via `NEXT_PUBLIC_API_URL` | Future critical | Copied IPO/assets/token/audit surfaces are not current FilmNet production behavior and will change |
| `filmnet-vod/admin-panel` | Admin panel repo | Under development | unknown | Future | Source not visible on scanned branch |
| `filmnet-vod/iplocator-panel` | IP locator panel repo | Under development | `filmnet-vod/iplocator` | Future | Source not visible on scanned branch |

### Subscription, Payment, And Monetization

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `neptune/subscriptions` | .NET service/API/worker | Subscription, entitlement, Saman gateway, cinema online, vouchers, discounts | SQL Server, Redis, RabbitMQ, Elasticsearch, SMS gRPC, PSP integrations | Critical | Scrat calls it over gRPC; Anouk routes through backoffice gateway `/subscription-service` |
| `filmnet-vod/payment` | .NET API/web/workers/libs | Non-Saman PSP clients, callbacks, payment gRPC, direct debit, store purchases | SQL Server, Redis, RabbitMQ, subscription gRPC, PSPs | Critical | Scrat calls gRPC; gateway callbacks hit REST/web surfaces |
| `filmnet-vod/filmnet.vod.subscription` | .NET REST facade | Third-party external subscription-plan access | local SQL Server, subscription gRPC, JWT | High | Active in production; V2 is the active public surface |
| `neptune/vast` | .NET API/worker | VAST/VMAP ad serving, campaigns, view impressions | SQL Server, Redis, RabbitMQ, CDN Manager, DeviceDetector, Quartz | High | Scrat calls VAST; Anouk routes through `/vast-service` |

### Catalog, Delivery, And CDN

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `neptune/cdn-manager` | .NET APIs/workers | Video files, transcode profiles, signed playback URLs, CDN auth, Worker.Origin | SQL Server, Redis, RabbitMQ, Elasticsearch, FTP/origin, media analyzer, IP locator, Edge Manager | Critical | Active transcode queue is `neptune_cdn_manager_transcode_video_file`; `Api.Auth` unused |
| `neptune/cdn-monitoring-manager` | Go gRPC service | Edge selection/routing, URL rewriting | SQL Server classification data, in-memory edge state, CDN Manager | Critical | Uses edge-monitoring data every second from Asiatech/TCI |
| `filmnet-vod/edge-monitoring` | .NET dashboard/worker | Edge stats polling, Influx metrics, Edge Manager sync | CDN Manager DB, edge stats URLs, InfluxDB, Edge Manager gRPC | High | Active in production and internal-only |
| `neptune/precache-manager` | Go HTTP service | Orchestrates hot-edge CDN cache warming | CDN Manager, precache agents, JSON status store, Telegram alerting | Medium/High | Active; humans/automation trigger `/precache`; no auth in front |
| `neptune/precache-agent` | Go HTTP agent | Warms edge-local HLS/MP4 cache | edge-local listener, precache manager callback | Medium/High | Edge deployment/protection needs validation |
| `neptune/cdndasbord` | .NET/Blazor dashboard/API | CDN dashboard/API candidate | CDN Manager data, Identity/JWT | Unknown | Production status and overlap with Anouk need validation |

### User, Watch, Analytics, And Data

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `neptune/user-activity` | .NET service | Bookmarks, ratings, comments/moderation | SQL Server, gRPC, stored procedures | High | Active; Scrat calls bookmark/rating/comment gRPC |
| `filmnet-vod/watchstat` | .NET gRPC API | Resume, watched list, continue-watch, supplier reports | Watchstat DB, playback worker data | High | Active canonical read service for Scrat |
| `neptune/notification-management` | .NET service | SMS pattern management and sending | SQL Server, Kavenegar, Asiatech, Hangfire, InTrack SSP | High | Active; Anouk manages patterns; Hangfire internal only |
| `filmnet-vod/intrack-worker` | .NET worker | Sync users, subscription/payment/ticket data, playback events to InTrack | Scrat DB, Neptune Subscription DB, Watchstat DB, InTrack API | Medium/High | Active; retries endlessly until HTTP 200; no failure alerts |
| `neptune/ga4worker` | .NET helper/stub | GA4 Measurement Protocol payload construction | GA4 config | Low/Inactive | Not used in any environment |
| `scrat/recommendation-system` | Python daily job + gRPC endpoint | Similar-content recommendations | Scrat SQL Server, Elasticsearch | Medium/High | Active; Scrat consumes Elasticsearch output |
| `filmnet-vod/thirdpartydataservice` | .NET API | Third-party catalog/content export with signed CDN URLs | catalog data, CDN URL/signing path | High | Used by web sitemap and Rubika |
| `filmnet-vod/iplocator` | .NET REST/gRPC service | IP-to-ISP/range and geo/access context | SQL Server, Scrat | High | IP locator panel is under development |

### Shared Contracts And Operational Tools

| Service / Repo | Runtime Type | Main Responsibility | Key Dependencies | Criticality | Validation Notes |
|---|---|---|---|---|---|
| `neptune/grpc-contract` | shared proto repo | Shared gRPC/protobuf contracts | consumers/generators across repos | Critical | Versioning and owner approval policy needed |
| `filmnet-vod/filmnetvodtools` | .NET worker plus deprecated tools | Active only for `FilmnetMessageWorkerService`; other projects/tools are deprecated and ignored | SQL Server, RabbitMQ, Redis/Searchia paths depending on enabled worker flags | High | Active workers: visit, playback, SMS, continue-watch, search-log, IP loader, Searchia |
| `filmnet-vod/bulkactions` | .NET console tool | Manual catalog/CDN bulk operations | Scrat DB, CDN Manager DB, CDN URLs | High risk | Must require explicit production approval/runbook |

## Key Dependency Edges

### Core Runtime Dependencies

| From | To | Dependency Type | Evidence / Notes |
|---|---|---|---|
| `scrat/scrat` | `neptune/cdn-manager` | gRPC/API integration | playback URL and video-file integration observed |
| `scrat/scrat` | `neptune/subscriptions` | gRPC/API integration | subscription/entitlement integration observed |
| `scrat/scrat` | `filmnet-vod/payment` | gRPC/API integration | payment integration observed |
| `scrat/scrat` | `neptune/vast` | gRPC/API integration | ad integration observed |
| `scrat/scrat` | `neptune/user-activity` | gRPC/API integration | bookmarks/ratings/user activity integration observed |
| `scrat/scrat` | `filmnet-vod/watchstat` | gRPC/API integration | watch profile integration observed |
| `scrat/scrat` | `filmnet-vod/iplocator` | gRPC/API integration | IP locator integration observed |
| `filmnet-vod/payment` | `neptune/subscriptions` | gRPC/client integration | subscription creation for store/payment flows |
| `filmnet-vod/filmnet.vod.subscription` | `neptune/subscriptions` | gRPC facade | package/check/create subscription facade |
| `neptune/backofficeapigateway` | downstream admin APIs | Ocelot routing + ACL | route ownership still needs production validation |
| `neptune/cdn-manager` | `neptune/cdn-monitoring-manager` | gRPC Edge Manager | URL rewriting / edge selection integration |
| `filmnet-vod/edge-monitoring` | `neptune/cdn-monitoring-manager` | gRPC sync | `SyncEdgeInfo` edge load sync |
| `filmnet-vod/edge-monitoring` | `neptune/cdn-manager` DB | direct SQL read | edge/use-case metadata |
| `neptune/precache-manager` | `neptune/cdn-manager` | signed URL retrieval | cache-warming orchestration |
| `neptune/precache-manager` | `neptune/precache-agent` | HTTP command/callback | edge cache warming |
| `filmnet-vod/intrack-worker` | InTrack API | external REST API | user/event sync |

### Data Store Dependencies

| Data Store / Area | Known Readers/Writers | Notes |
|---|---|---|
| Scrat SQL Server | `scrat/scrat`, Anil, InTrack worker, recommendation, bulkactions | Scrat owns auth/profile/catalog domains |
| Neptune Subscription SQL Server | `neptune/subscriptions`, `filmnet-vod/payment`, InTrack worker, WatchStat snapshots | User subscription state lives here; gateway split is Saman in subscriptions, others in payment |
| CDN Manager SQL Server | `neptune/cdn-manager`, edge-monitoring, WatchStat snapshots, bulkactions | Operational changes are high risk |
| Watchstat SQL Server | `filmnet-vod/watchstat`, `FilmnetMessageWorkerService`, InTrack worker | Playback worker writes rows consumed by WatchStat |
| Elasticsearch / Searchia | `scrat/scrat`, recommendation, subscription/cdn/vast service helpers, `FilmnetMessageWorkerService` Searchia worker | Searchia is active primary search |
| Redis | `scrat/scrat`, payment, subscriptions, gateway, CDN/VAST services, continue-watch worker | Cache semantics need service-specific validation |
| RabbitMQ | `scrat/scrat`, payment, subscriptions, CDN/VAST services, `FilmnetMessageWorkerService` | Active worker flags and queue topology need service-specific validation |
| InfluxDB | `filmnet-vod/edge-monitoring` | Stores edge statistics |

## Critical Workflows

### Playback

```mermaid
sequenceDiagram
  participant Client
  participant Scrat as scrat/scrat
  participant CDNManager as neptune/cdn-manager
  participant EdgeManager as neptune/cdn-monitoring-manager
  participant CDN as CDN edge/shield/origin
  participant WatchStat as filmnet-vod/watchstat
  participant VAST as neptune/vast

  Client->>Scrat: request content/playback data
  Scrat->>CDNManager: request signed playback URL
  CDNManager->>EdgeManager: edge URL rewrite/selection
  EdgeManager-->>CDNManager: selected edge URL
  CDNManager-->>Scrat: authorized playback URL
  Scrat->>VAST: ad decision path when enabled
  Scrat-->>Client: playback config
  Client->>CDN: HLS/MP4 playback
  Client->>Scrat: playback/reporting events
  Scrat->>WatchStat: watch/resume integration
```

Validation gaps:

- detailed cache invalidation runbook beyond file-path invalidation
- alerting/escalation improvements beyond edge monitoring and human reports

### Subscription And Payment

```mermaid
flowchart LR
  Client["Client / Admin / Third party"]
  Scrat["scrat/scrat"]
  Payment["filmnet-vod/payment"]
  NeptuneSub["neptune/subscriptions"]
  Facade["filmnet-vod/filmnet.vod.subscription"]
  PSP["Payment Providers"]
  Store["Android Stores"]
  Notification["notification-management"]

  Client --> Scrat
  Client --> Facade
  Scrat --> Payment
  Scrat --> NeptuneSub
  Facade --> NeptuneSub
  Payment --> PSP
  Payment --> Store
  Payment --> NeptuneSub
  NeptuneSub --> Notification
```

Validation gaps:

- detailed provider runbooks for gateway-specific confirmation flows
- direct-debit and store-purchase runbooks

Human owner:

- Kamran Abdi owns payment and subscription domains.

### Admin Change Path

```mermaid
flowchart LR
  Anil["Anil"]
  Anouk["Anouk"]
  V2Admin["V2 Admin Panel"]
  ScratInternal["scrat/scrat Api.Internal"]
  Gateway["backofficeapigateway"]
  NeptuneServices["Neptune services"]
  NewAdminBackend["New admin backend\nowner: Mohammad CDN\nrepo/API TBD"]

  Anil --> ScratInternal
  Anouk --> Gateway
  Gateway --> NeptuneServices
  V2Admin --> NewAdminBackend
```

Validation gaps:

- final backend repo/API boundary behind the new admin panel
- cutover plan from current Anil/Anouk workflows to the fresh unified admin
  panel

### CDN Operations

```mermaid
flowchart LR
  Anouk["Anouk CDN screens"]
  CDNManager["neptune/cdn-manager"]
  EdgeMonitoring["filmnet-vod/edge-monitoring"]
  EdgeManager["neptune/cdn-monitoring-manager"]
  PrecacheManager["neptune/precache-manager"]
  PrecacheAgent["neptune/precache-agent"]
  CDNInfra["nginx edge / ATS shield / origin"]
  BulkActions["filmnet-vod/bulkactions"]

  Anouk --> CDNManager
  CDNManager --> EdgeManager
  EdgeMonitoring --> EdgeManager
  EdgeMonitoring --> CDNManager
  PrecacheManager --> CDNManager
  PrecacheManager --> PrecacheAgent
  PrecacheAgent --> CDNInfra
  BulkActions --> CDNManager
  BulkActions --> CDNInfra
```

Validation gaps:

- precache-agent deployment and cache-type vocabulary
- precache trigger protection
- manual bulk-action approval and rollback

Human owner:

- Mohammad Allah Verdi ("Mohammad CDN") owns CDN Manager and
  transcoder-related backend work.

## Risk And Approval Map

| Change Area | Risk Level | Required Human Review |
|---|---|---|
| Playback URL/CDN routing | Critical | Farzan + Backend lead + DevOps/Infrastructure + QA |
| CDN routing/edge monitoring | Critical | Farzan + Mohammad CDN + Backend lead + DevOps/Infrastructure |
| Subscription/payment/provider/direct debit | Critical | Marketing team + Kamran Abdi + Backend lead + QA |
| Store purchases | Critical | Marketing team + Kamran Abdi + Backend lead + Mobile lead + QA |
| Admin RBAC/permissions | High | Frontend team + Backend team; Mohammad CDN if new admin backend is affected |
| Manual top-up/KYC/settlement redrive | High/Critical | Farzan + affected service owner + Backend lead + QA; finance/compliance if applicable |
| Content publishing/transcode | High | Farzan + Mohammad CDN + Backend lead + Frontend lead + QA; DevOps/Infra if delivery affected |
| Watch history/resume | High | Farzan + Backend lead + QA |
| VAST/ad-serving | High | Content team + Backend lead + QA; Farzan/commercial owner if applicable |
| Third-party data export | High | Farzan + Backend lead + Security/DevOps if external access changes |
| InTrack analytics sync | Medium/High | Backend team + Marketing team + QA |
| Recommendation output | Medium/High | Farzan + Backend/Data owner + QA |
| Manual bulk operations | High/Critical | Farzan + Backend lead + DBA + QA; DevOps/Infra if CDN/storage affected |

## Placeholder Or Unresolved Repositories

| Repository | Observed State | Next Step |
|---|---|---|
| `filmnet-vod/admin-panel` | Under development; scanned `main` only had default README | Locate implementation branch/repo |
| `filmnet-vod/iplocator-panel` | Under development; scanned `main` only had default README | Locate implementation branch/repo |
| `neptune/ga4worker` | helper/stub only; not used in any environment | Keep inactive unless product revives backend GA4 |
| `neptune/cdndasbord` | Experimental internal dashboard; does not replace Anouk | Confirm reachable endpoints before relying on it |

## Highest-Priority Validation Questions

1. What is the final backend repo/API boundary for the fresh unified admin panel?
2. What is the cutover plan from current Anil/Anouk workflows to the new admin panel?
3. What protection should be added in front of `neptune/precache-manager`?
4. What dry-run, audit, and rollback process should exist for `filmnet-vod/bulkactions`?
5. What alerting should exist for InTrack sync failures and recommendation refresh failures?
6. What is the production deployment map for `neptune/precache-agent`?
7. What security model should apply to third-party data export signed URLs?
