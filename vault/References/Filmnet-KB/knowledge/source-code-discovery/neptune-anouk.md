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
  - "neptune-anouk"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/neptune-anouk.md
source_sha: dc2ea1a4a4ae82685e5e7d1eccc38881a076c4c663e1f15ceb61a9fa296819ba
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source Code Discovery: neptune/anouk

## Repository

- Namespace: `neptune`
- Repository: `anouk`
- Local path: `source-repos/neptune/anouk`
- Branch inspected: `develop`
- Inspection mode: read-only source scan

## Summary

`neptune/anouk` is the newer FilmNet admin frontend. It is a React/TypeScript
Vite application, deployed as static frontend assets served by nginx. It appears
to be designed for the newer Neptune/backoffice service architecture and talks
to a gateway-style API using service path prefixes such as
`/subscription-service`, `/cdn-manager-service`, `/vast-service`, and
`/video-content-service`.

## Confirmed From Code

### Technology Stack

- React 17
- TypeScript 4.3
- Vite 2
- Material UI 5
- Emotion
- React Router
- Axios
- React Intl
- CASL for frontend access control
- Notistack notifications
- Recharts
- Video.js
- Dailymotion VAST/VMAP client libraries
- Jest / vite-jest

### Runtime / Deployment

- Static frontend served by nginx.
- Dockerfile path: `ci/Dockerfile`
- Kubernetes manifests under `k8s/`.
- Kubernetes namespace: `neptune`
- Kubernetes service name: `anouk`
- Service NodePort: `30006`
- GitLab CI includes templates from `iac/cicd`:
  - `anouk/anouk-build.yml`
  - `anouk/anouk-dockerize.yml`
  - `anouk/anouk-deploy.yml`

### Environment Configuration

Production:

- `VITE_API_URL=https://api-v3.scratnet.com/`
- `VITE_API_INTERNAL=https://cdn-internal.scratnet.com`

Nightly/development:

- `VITE_API_URL=https://backoffice-gateway.fnightly.com`
- `VITE_API_INTERNAL=https://cdn-internal.fnightly.com`

### API Architecture

Anouk defines an Axios `session` using `VITE_API_URL`.

It also defines:

- `sessionTest` hardcoded to `https://api-v3.scratnet.com`
- `internalApiSession` using `VITE_API_INTERNAL`
- a `notHeaderSession` hardcoded to `http://172.19.5.63:80`
- another VAST-specific `notHeaderSession` hardcoded to `http://79.127.42.52:6034`

### Authentication / Authorization

- Auth state is stored in `localStorage` as `state`.
- Bearer token is read from `state.accessToken.accessToken`.
- On HTTP 401, the frontend redirects to `/#/login`.
- Frontend authorization uses CASL.
- User resources are converted into route permissions.

### Service Prefixes

Anouk has API modules for:

- ACL: `/acl-service`
- CDN Manager: `/cdn-manager-service`
- Cinema Online: `/subscription-service/cinema-online`
- Customer Management: `/customer-service`
- MIS reports: `/SSRS-service`
- Player/internal API: `VITE_API_INTERNAL`
- Subscription: `/subscription-service`
- Suppliers: `/suppliers-service`
- Supplier reports through watch profile internal APIs
- Survey: `/survey-service`
- User Activity: `/user-activity-service`
- VAST: `/vast-service`
- Video Content: `/video-content-service`
- Watch Stats: `/watch-stats-service`
- Widget: `/widget-service`

### Main Admin Areas

Routes/pages confirm Anouk manages or reports on:

- video contents
- seasons and episodes
- video files
- transcode profiles
- categories
- genres
- tags
- casts
- awards
- countries
- widgets
- home widgets
- Android channel widgets
- ACL users, roles, and resources
- VAST advertisements
- VAST campaigns
- VAST MSISDN exceptions
- VAST impression reports
- subscription plans
- subscription plan groups
- discount policies
- voucher policies
- ticket discount policies
- ticket voucher policies
- subscription reports/histograms
- cinema online tickets
- customer search/details/reports/histograms
- customer devices/subscriptions/online cinema/tracking info
- watched content reports
- traffic/watch-time/user watch stats
- suppliers and supplier reports
- user activity comments
- MIS/SSRS reports

Survey routes and pages exist, but some survey routes are commented out in the
main route list.

### Tests

One test file was found:

- `src/utils/validation.test.ts`

## Inferred From Code

- Anouk is the newer modular admin frontend for Neptune/backoffice services.
- `api-v3.scratnet.com` is likely a production backoffice gateway.
- `backoffice-gateway.fnightly.com` is likely a nightly/development gateway.
- Anouk does not appear to call `scrat/scrat` `Api.Internal` directly in the
  same way Anil does; it uses service-prefixed gateway routes.
- Anouk overlaps with Anil in catalog/content/admin areas, but is broader or
  more modular for newer services such as subscriptions, VAST, CDN manager,
  customer management, watch stats, user activity, and ACL.

## Needs Human Validation

- Is `https://api-v3.scratnet.com/` the production backoffice gateway for Anouk?
- Which backend service owns each gateway prefix?
- Which Anouk modules are active in production?
- Which Anil modules have migrated to Anouk?
- Which modules still need Anil?
- Is `VITE_API_INTERNAL` used only for CDN/player details?
- Are hardcoded internal IPs still active:
  - `http://172.19.5.63:80`
  - `http://79.127.42.52:6034`
- Why is `sessionTest` hardcoded to production `https://api-v3.scratnet.com`?
- Is survey intentionally disabled in the main route list?
- Who owns Anouk development and deployment?

## Production Risks / Sensitive Areas

- Anouk has access to many operational and commercial domains:
  subscriptions, vouchers, discounts, cinema online, VAST ads, CDN/video files,
  customer data, ACL/RBAC, watch stats, widgets, and MIS reports.
- Hardcoded internal IPs exist in API code.
- `sessionTest` points at production `api-v3.scratnet.com`.
- Only one test file was found in the first scan.
- Frontend route access depends on CASL resources returned in auth state.

## Suggested Knowledge Base Updates

- Treat Anouk as confirmed newer React/TypeScript/Vite admin frontend.
- Document Anouk as gateway/service-prefix based, unlike Anil's Scrat
  `Api.Internal` dependency.
- Add its confirmed service prefixes to the service map.
- Keep migration split between Anil and Anouk as an explicit open question.
