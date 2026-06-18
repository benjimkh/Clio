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
  - "scrat-carla"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-carla.md
source_sha: 91ec636d9c36f7d4b00b09b9d0013b06ca37f503c880d0d0f62e3b7f35ce7339
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: scrat/carla

## Repository

- namespace: `scrat`
- repository: `carla`
- local path: `source-repos/scrat/carla`
- inspected branch: `master`
- scan type: read-only source inspection
- scan status: initial scan completed

## High-Level Classification

Carla is the FilmNet TV-oriented web client.

Confirmed from source:

- Next.js `11.x` frontend application.
- React `17.x` and TypeScript application.
- Uses server-side rendering for home, search/content listing, content detail,
  category, and playback bootstrap pages.
- Uses Emotion, React Intl, SWR, Axios, SignalR, Zustand, XState, and
  TV-oriented spatial navigation code.
- Uses a local git submodule at `lib/v` for player components/utilities.
- The `lib/v` submodule points to `neptune/v` and was not initialized in the
  local clone during this scan.

## Product Surface

Confirmed routes and features include:

- home page widgets
- search/content listing
- categories and genres
- category detail pages
- content detail pages
- cinema online listing
- playback page
- QR login
- mobile/OTP login fallback
- session limit handling
- user profile/account page
- bookmarks
- continue watching
- watch history
- packages/subscription redirect page
- cinema ticket redirect page
- Android TV app landing/download page
- mobile-view redirect/helper page
- version page
- development user-agent inspection page

## TV / Device-Oriented Behavior

Confirmed:

- API requests send `X-platform: WebTv`.
- Device login payloads identify `platform: web_tv`.
- Device information is derived from browser user-agent with Bowser.
- The UI includes spatial-navigation setup and D-pad components.
- Main menu is optimized for TV-style navigation and includes search, home,
  categories/genres, cinema, user, subscription, app download, and D-pad
  actions.
- QR login uses SignalR remote authentication and displays a QR code pointing to
  the main website TV pairing route.

## Runtime / Deployment

Confirmed:

- Docker base image is Node `14.16.1` Alpine from an internal ScratNet registry.
- Container exposes port `3000`.
- Production runtime command is `pm2-runtime npm -- start`.
- GitLab CI includes shared pipeline definitions from `iac/cicd` for Carla
  build, dockerize, and deploy stages.
- Build config sets `GIT_SUBMODULE_STRATEGY: recursive`.

Environment variable names observed:

- `NEXT_PUBLIC_API_BASE_URL`
- `NEXT_PUBLIC_API_BASE_URL_SSR`
- `NEXT_PUBLIC_BASE_URL`
- `NEXT_PUBLIC_WEBSITE_URL`
- `NEXT_PUBLIC_VERSION`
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
- Client requests use bearer access tokens from local cached state.
- Unauthorized responses clear cached user state and redirect to login.

Confirmed API domains used by Carla:

- home widgets
- categories and genres
- video content listing and search filters
- video content detail
- video content list items
- video content artists
- series data
- client configuration/category filters
- cinema online anonymous listing
- current user
- OTP login
- session-limit kill and login
- logout
- remote access / QR login
- bookmarks
- watch history
- continue watching
- personal home page widgets
- playback URLs
- playback reporting
- conditional content properties
- popup/system messages
- user ISP/IP lookup

## Playback

Confirmed from Carla source:

- Playback page bootstraps content metadata through SSR.
- Playback requires an authorized user before fetching playable video data.
- Primary/trailer playback modes exist.
- Playback reports current time back to backend APIs.
- Playback redirects to login, package purchase, or ticket purchase depending on
  authorization and entitlement errors.
- The selected player technology is stored in the `filmNetPlayerTechConfig`
  cookie.
- The source code contains both `mp4` and `hls` playback paths.
- Primary playback defaults to `mp4` unless a valid stored cookie selects `hls`;
  trailer playback defaults to `hls`.
- MP4 quality selection exists for HD/SD using returned MP4 URL variants.
- The code warns users when browser/network Data Saver is enabled for MP4
  playback.

Product note:

- Previous human-provided knowledge said Carla is MP4-only. The current source
  contains HLS code paths as well. Validate whether HLS is production-enabled,
  legacy, experimental, or only used for trailers.

## Observability / Analytics

Confirmed:

- Sentry client/server configuration files exist.
- Sentry project is configured as `carla-ssr`.
- Sentry initializes when runtime DSN configuration exists.
- Google Tag Manager is initialized in production with a hardcoded GTM ID.
- User cookies are passed into Sentry helper code on selected SSR routes.

## Dependencies

Major dependency categories:

- Next.js / React / TypeScript
- Axios and SWR
- Emotion styling
- React Intl
- SignalR client for remote QR login
- Bowser for browser/device parsing
- XState and Zustand for state/machine logic
- `hls.js`
- Sentry
- Google Tag Manager
- `lscache`
- local `lib/v` player submodule

## Tests / Verification

Observed:

- No dedicated test script was found in `package.json`.
- `npm run lint` exists.

Not run during this scan:

- Dependency installation and frontend lint/build were not run as part of this
  read-only discovery pass.
- The `lib/v` submodule was not initialized locally during this scan, so player
  internals were not inspected.

## Inferred

- Carla likely consumes the same public backend API family as Camila, but with
  `WebTv` platform behavior.
- Carla's QR login depends on the main website TV pairing route and backend
  remote-authentication SignalR endpoint.
- Playback URL generation likely depends on backend/CDN-manager paths rather
  than direct browser access to CDN Manager.

These inferences need team validation before being treated as architecture
facts.

## Needs Validation

- Whether Carla is active in production at `tv.filmnet.ir`.
- Exact supported TV browsers and devices.
- Whether HLS is production-enabled, legacy, experimental, or trailer-only.
- Whether MP4-only is still the intended product rule.
- Which service owns the SignalR remote-authentication endpoint.
- Production deployment pipeline and approval process.
- Whether the `neptune/v` player submodule is shared with other clients.
- Which backend owns each API route consumed by Carla.
- Secret cleanup/rotation status for checked-in Sentry-related values.
