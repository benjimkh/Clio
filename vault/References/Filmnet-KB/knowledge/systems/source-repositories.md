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
  - "source-repositories"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/source-repositories.md
source_sha: c8ee6e81985fa0884a0ac19c21bbe6ce5c5487a43bcf8bebeeee48b84aa2cea1
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Source Repositories

## Purpose

This document tracks known FilmNet source repositories that are currently being
updated or maintained. Repository names are not treated as full architecture
documentation by themselves; each repo still needs source-code review or team
validation before its exact responsibility, dependencies, and production role
are considered confirmed.

## Git Hosts

Known hosts:

- `git.scratnet.com`
- `github.com`

Example SSH clone format:

```text
git clone git@git.scratnet.com:scrat/recommendation-system.git
```

## Local Clone Location

For source-code discovery, repositories are cloned locally under:

```text
source-repos/<namespace>/<repository>
```

The `source-repos/` directory is ignored by git and must remain local-only.

## Branch Selection Rule For Source Scans

For backend/service repositories, prefer `prod` when it exists. If a backend
repository does not have `prod`, use `develop` when available. If neither exists,
record the branch that was scanned explicitly in the discovery note.

## Known Active / Maintained Repositories

| Repository | Namespace | URL | Initial Classification | Validation Status |
|---|---|---|---|---|
| anouk | neptune | https://git.scratnet.com/neptune/anouk | Newer React/TypeScript/Vite admin frontend; target replacement by unified admin panel | Initial source-code scan completed |
| notification-management | neptune | https://git.scratnet.com/neptune/notification-management | .NET SMS notification and notification-pattern service | Initial source-code scan completed on `prod` |
| cdndasbord | neptune | https://git.scratnet.com/neptune/cdndasbord | Experimental internal CDN dashboard/API for backend and DevOps edge management | Initial source-code scan completed on `develop`; spelling is intentional |
| subscriptions | neptune | https://git.scratnet.com/neptune/subscriptions | .NET subscription/payment/cinema online ticketing service; payment/subscription domain owned by Kamran Abdi | Initial source-code scan completed on `develop`; no plain `prod` branch observed |
| cdn-manager | neptune | https://git.scratnet.com/neptune/cdn-manager | .NET CDN/video-file/transcoding and playback URL management service; owned by Mohammad CDN | Initial source-code scan completed on `prod` |
| grpc-contract | neptune | https://git.scratnet.com/neptune/grpc-contract | Shared protobuf/gRPC service contracts | Initial source-code scan completed on `prod` |
| vast | neptune | https://git.scratnet.com/neptune/vast | .NET VAST/VMAP advertising service | Initial source-code scan completed on `prod` |
| cdn-monitoring-manager | neptune | https://git.scratnet.com/neptune/cdn-monitoring-manager | Go Edge Manager / CDN edge-selection service | Initial source-code scan completed on `main`; no `prod`/`develop` branch observed |
| user-activity | neptune | https://git.scratnet.com/neptune/user-activity | .NET user activity service for bookmarks, ratings, and comments | Initial source-code scan completed on `prod` |
| precache-agent | neptune | https://git.scratnet.com/neptune/precache-agent | Go CDN edge cache-warming agent | Initial source-code scan completed on `main`; no `prod`/`develop` branch observed |
| precache-manager | neptune | https://git.scratnet.com/neptune/precache-manager | Go CDN precache orchestration service | Initial source-code scan completed on `main`; no `prod`/`develop` branch observed |
| backofficeapigateway | neptune | https://git.scratnet.com/neptune/backofficeapigateway | .NET 7 Ocelot backoffice API gateway plus ACL/auth service | Initial source-code scan completed on `prod` |
| ga4worker | neptune | https://git.scratnet.com/neptune/ga4worker | .NET GA4 Measurement Protocol helper/stub; not used in any environment | Initial source-code scan completed on `main`; `develop-api` exists but no plain `develop`/`prod` branch observed |
| anil | scrat | https://git.scratnet.com/scrat/anil | Legacy React/TypeScript admin frontend; target replacement by unified admin panel | Initial source-code scan completed |
| camila | scrat | https://git.scratnet.com/scrat/camila | Next.js main FilmNet website | Initial source-code scan completed |
| carla | scrat | https://git.scratnet.com/scrat/carla | Next.js TV-oriented FilmNet website | Initial source-code scan completed |
| scrat | scrat | https://git.scratnet.com/scrat/scrat | Core .NET backend solution candidate | Initial source-code scan completed on `prod` |
| indra | scrat | https://git.scratnet.com/scrat/indra | Android mobile and Android TV multi-module codebase | Initial source-code scan completed |
| recommendation-system | scrat | https://git.scratnet.com/scrat/recommendation-system | Active daily Python recommendation job plus gRPC endpoint | Initial source-code scan completed |
| filmnetvodtools | filmnet-vod | https://git.scratnet.com/filmnet-vod/filmnetvodtools | Active only for `FilmnetMessageWorkerService`; other tools/projects are deprecated and ignored | Initial source-code scan completed on `prod`; active workers are visit, playback, SMS, continue-watch, search-log, IP loader, and Searchia |
| filmnet-bot | filmnet-vod | https://git.scratnet.com/filmnet-vod/filmnet-bot | .NET 7 Bale bot for FilmNet web-app entry/contact capture | Initial source-code scan completed on `develop`; no `prod` branch observed |
| payment | filmnet-vod | https://git.scratnet.com/filmnet-vod/payment | .NET VOD payment platform: REST/gRPC APIs, PSP clients, direct-debit and store-purchase workers; payment/subscription domain owned by Kamran Abdi | Initial source-code scan completed on `prod` |
| filmnet.vod.subscription | filmnet-vod | https://git.scratnet.com/filmnet-vod/filmnet.vod.subscription | .NET REST/JWT subscription facade over Neptune subscription gRPC; payment/subscription domain owned by Kamran Abdi | Initial source-code scan completed on `prod` |
| iplocator | filmnet-vod | https://git.scratnet.com/filmnet-vod/iplocator | .NET gRPC/REST IP locator and ISP range management service | Initial source-code scan completed on `prod` |
| custom-landing | filmnet-v2 | https://git.scratnet.com/filmnet-v2/custom-landing | Next.js campaign landing frontend for OTP/festival registration | Initial source-code scan completed |
| thirdpartydataservice | filmnet-vod | https://git.scratnet.com/filmnet-vod/thirdpartydataservice | .NET third-party catalog/content export API with signed CDN URLs | Initial source-code scan completed on `prod` |
| watchstat | filmnet-vod | https://git.scratnet.com/filmnet-vod/watchstat | Active WatchStat gRPC API for resume/history/continue-watch reads | Initial source-code scan completed on `prod`; only `Filmnet.VOD.WatchStat.Api` is used |
| edge-monitoring | filmnet-vod | https://git.scratnet.com/filmnet-vod/edge-monitoring | .NET CDN edge monitoring dashboard/worker with Influx and Edge Manager sync | Initial source-code scan completed on `main`; no `prod`/`develop` branch observed |
| Filmnet-KMP | github/benjimkh | git@github.com:benjimkh/Filmnet-KMP.git | Kotlin Multiplatform rewrite for Android mobile, Android TV, iOS, plus candidate tvOS/web targets | Initial source-code scan completed on `main`; replaces the incorrect `filmnet-v2/filmnet-mobile-kmp` placeholder |
| intrack-worker | filmnet-vod | https://git.scratnet.com/filmnet-vod/intrack-worker | .NET worker syncing users, transactions, and playback events to InTrack | Initial source-code scan completed on `develop`; no `prod` branch observed |
| filmnet-admin-panel | filmnet-v2 | https://git.scratnet.com/filmnet-v2/filmnet-admin-panel | Under-development fresh unified admin frontend intended to replace Anil and Anouk; backend owner is Mohammad CDN | Initial source-code scan completed; copied non-FilmNet modules are expected to change |
| admin-panel | filmnet-vod | https://git.scratnet.com/filmnet-vod/admin-panel | Under-development admin-panel repository; scanned main branch contains only default README | Repository placeholder scanned |
| bulkactions | filmnet-vod | https://git.scratnet.com/filmnet-vod/bulkactions | .NET manual bulk operations console tool for catalog/CDN actions | Initial source-code scan completed |
| iplocator-panel | filmnet-vod | https://git.scratnet.com/filmnet-vod/iplocator-panel | Under-development IP locator panel repository; scanned main branch contains only default README | Repository placeholder scanned |

## Production-Critical Repositories

Masih identified the most critical repositories for approval and incident
escalation as:

- `scrat/scrat`
- `neptune/subscriptions`
- `filmnet-vod/payment`
- `neptune/cdn-manager`

## Initial Domain Grouping

### Admin / Backoffice

- `neptune/anouk`
- `scrat/anil`
- `neptune/backofficeapigateway`
- `filmnet-v2/filmnet-admin-panel`
- `filmnet-vod/admin-panel`

### Client Products

- `scrat/camila`
- `scrat/carla`
- `scrat/indra`
- `filmnet-vod/filmnet-bot`
- `filmnet-v2/custom-landing`
- `github/benjimkh/Filmnet-KMP`

### Subscription / Monetization

- `neptune/subscriptions`
- `neptune/vast`
- `filmnet-vod/payment`
- `filmnet-vod/filmnet.vod.subscription`

### CDN / Delivery Operations

- `neptune/cdndasbord`
- `neptune/cdn-manager`
- `neptune/cdn-monitoring-manager`
- `neptune/precache-agent`
- `neptune/precache-manager`
- `filmnet-vod/edge-monitoring`

### Analytics / Activity / Recommendation

- `neptune/user-activity`
- `neptune/ga4worker`
- `scrat/recommendation-system`
- `filmnet-vod/iplocator`
- `filmnet-vod/thirdpartydataservice`
- `filmnet-vod/watchstat`
- `filmnet-vod/intrack-worker`

### Partner / Data Export

- `filmnet-vod/thirdpartydataservice`

### Geo / IP / Access Context

- `filmnet-vod/iplocator`
- `filmnet-vod/iplocator-panel`

### Legacy / Operational Tools

- `filmnet-vod/filmnetvodtools`
- `filmnet-vod/bulkactions`

### Shared Contracts

- `neptune/grpc-contract`

### Unknown / Needs Classification

None currently listed.

## Source-Code Review Checklist

For each cloned repository, collect:

- primary language and framework
- runtime type: frontend, backend service, worker, library, gateway, dashboard
- public/internal APIs
- database dependencies
- cache/queue dependencies
- external integrations
- deployment files: Dockerfile, CI, Helm, Kubernetes, compose, systemd
- environment variables by name, without secret values
- ownership hints: README, CODEOWNERS, maintainers, package metadata
- test coverage and test commands
- production criticality
- related FilmNet domains and workflows

## Important Constraint

Do not record secret values, tokens, passwords, private keys, or production
credentials in the knowledge base. Environment variable names are useful;
their values are not.
