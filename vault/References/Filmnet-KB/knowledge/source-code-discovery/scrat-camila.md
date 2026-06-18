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
  - "scrat-camila"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-camila.md
source_sha: 4aa87783ac018e353f6d257e550606a246a76c14624dacd8fd4b506196074625
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: scrat/camila

## Repository

- namespace: `scrat`
- repository: `camila`
- local path: `source-repos/scrat/camila`
- inspected branch: `master`
- scan type: read-only source inspection
- scan status: initial scan completed

## High-Level Classification

Camila is the main FilmNet user-facing website.

Confirmed from source:

- Next.js `11.x` frontend application.
- React `17.x` and TypeScript application.
- Uses server-side rendering for major public pages such as home and content
  detail pages.
- Uses `video.js` for browser playback.
- Uses Axios and SWR for API access and client-side data fetching.
- Uses Sentry and Google Tag Manager.
- Docker image runs the Next.js app with `pm2-runtime npm -- start`.

## Product Surface

Confirmed routes and features include:

- home page widgets and main slider
- content detail pages
- content categories and genres
- artist pages
- playback page
- full search
- login, register, OTP/password, SSO, logout, remote access, and session flows
- user profile switching and profile PIN/reset flows
- user account pages
- bookmarks
- continue watching
- watch history
- subscriptions and packages
- payment success/failure flows
- cinema online tickets and ticket payment flows
- TV pairing / QR authentication pages
- 724 webview-related pages
- apps, FAQ, about, rules, ads, contact, and other static pages
- live stream page

## Runtime / Deployment

Confirmed:

- Docker base image is an internal Node `14.16.1` Alpine image.
- npm registry is configured to an internal ScratNet repository during build.
- The container exposes port `3000`.
- Production runtime command is `pm2-runtime npm -- start`.
- Environment files exist for local development, production, stage, and lab
  style deployments.

Environment variable names observed:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_API_BASE_URL_SSR`
- `NEXT_PUBLIC_GTM_ID`
- `NEXT_PUBLIC_VERSION`
- `NEXT_PUBLIC_APP_ANDROID`
- `NEXT_PUBLIC_TV_ANDROID`
- `SENTRY_DSN`
- `NEXT_PUBLIC_SENTRY_DSN`
- `SENTRY_ENVIRONMENT`
- `SENTRY_URL`
- `SENTRY_AUTH_TOKEN`

Important security note:

- Several checked-in environment/config files contain credential-looking Sentry
  values. Values were not copied into this knowledge base. These should be
  reviewed with DevOps/security for removal from git history and rotation if
  still valid.

## API Integration

Confirmed:

- Client-side API base URL comes from `NEXT_PUBLIC_API_BASE_URL`.
- Server-side/public API base URL comes from `NEXT_PUBLIC_API_BASE_URL_SSR`.
- API requests send `X-platform: Web`.
- API requests include app/client version through `version-number`.
- Authenticated client requests use bearer access tokens from cached client
  storage.
- Requests may include `user-id`, `device-id`, and `X-Profile-Token`.
- Response handling includes redirects for unauthorized access, profile
  authorization failures, payment-required playback, and age restriction cases.

Confirmed API domains used by the website:

- user self/profile/session APIs
- access token and login/OTP/password APIs
- content catalog and content aggregate APIs
- widgets and personal widgets
- categories, genres, and artists
- search and search click tracking
- comments
- bookmarks
- ratings, likes, and dislikes
- playback file/configuration and playback reporting
- subscriptions, plans, package groups, payment gateway, and transactions
- cinema online ticket invoice, purchase, payment gateway, and transactions
- user tickets
- survey and survey groups
- popup/system messages
- SSO checks
- client configuration
- live content
- user ISP/IP lookup

## Playback

Confirmed:

- Playback uses `video.js`.
- Playback page fetches content metadata and playback configuration before
  rendering the player.
- Playback supports primary video and trailer modes.
- Playback handles content series/season context and next episode state.
- Playback service can request both HLS-style URLs and MP4 URLs from backend
  playback APIs.
- Subtitles/VTT are supported.
- Live stream behavior exists in player logic.
- VAST/VMAP client libraries and a custom ad plugin are present; player logic
  integrates VAST when content configuration includes a VAST URL.
- Playback error handling redirects users to package purchase, ticket purchase,
  or content detail pages depending on response status and content flags.

## Observability / Analytics

Confirmed:

- Sentry client and server configuration files exist.
- Sentry is initialized when DSN runtime configuration exists.
- Google Tag Manager is initialized from runtime configuration.
- Search click tracking is sent to backend APIs.
- Playback report APIs are called from player services.

## Dependencies

Major dependency categories:

- Next.js / React / TypeScript
- Axios and SWR
- Emotion styling
- Zustand-like state usage through local stores
- `video.js` plus quality-levels and ads integrations
- VAST/VMAP libraries
- SignalR client
- Sentry
- Google Tag Manager
- `lscache` and browser storage helpers

## Tests / Verification

Observed:

- No dedicated test script was found in `package.json`.
- `npm run lint` exists.

Not run during this scan:

- Dependency installation and frontend lint/build were not run as part of this
  read-only discovery pass.

## Inferred

- Camila likely consumes the FilmNet public API surface provided by
  `scrat/scrat` and/or gateway-routed backend services.
- Subscription and cinema online flows likely integrate with
  `neptune/subscriptions` indirectly through the public backend API layer.
- Playback URL generation likely depends on CDN Manager through backend APIs,
  not directly from the browser.

These inferences need team validation before being treated as architecture
facts.

## Needs Validation

- Whether Camila serves all browser traffic or only desktop/laptop-class browser
  traffic.
- Production hostnames and deployment pipeline.
- Whether production API base URLs point directly at `scrat/scrat`, a gateway,
  or another edge/API layer.
- Which backend owns each API route used by Camila.
- Active browser support matrix.
- Whether PWA support is intentionally disabled or planned.
- Current VAST enablement rules by content/platform.
- Official frontend owner and release approval process.
- Secret cleanup/rotation status for checked-in Sentry-related values.
