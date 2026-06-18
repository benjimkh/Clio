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
  - "client-applications"
created: 2026-06-11
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/systems/client-applications.md
source_sha: 7c02efb58c50241b934c50441b31b552e511f2acc8b1f74642eb2184ce8d8482
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# FilmNet Client Applications

## Purpose

This document maps FilmNet user-facing client applications, their product role,
known capabilities, target devices, and unresolved questions.

## Website

### Product / Code Name

Camila

### URL

https://filmnet.ir

### Known Source Repository

- `scrat/camila`

### Description

Full version of the FilmNet website.

Confirmed from source:

- Next.js `11.x` application.
- React `17.x` and TypeScript.
- Server-side rendering is used for major public pages such as home and content
  details.
- Dockerized Node runtime uses `pm2-runtime npm -- start`.

### Target Devices

- laptop
- desktop computer
- larger browser views
- mobile browser traffic

### Known Capabilities

- full website experience
- browser playback
- full search feature
- home widgets and main slider
- content details, categories, genres, and artist pages
- login, register, OTP/password, SSO, and session flows
- multiple profile flows, including PIN/reset screens
- user bookmarks, continue watching, history, subscriptions, tickets, and
  devices pages
- subscription/package and payment flows
- cinema online ticket purchase/payment flows
- TV pairing / QR authentication pages
- live stream page
- VAST/VMAP ad integration path in browser player

### Notes

- This is the main web experience for users on computers.
- Camila also serves mobile browser traffic.
- Production API calls go through Scrat `Api.Public`.
- Playback uses `video.js`.
- Playback code contains HLS-style and MP4 URL paths plus subtitle/VTT support.
- Runtime configuration uses public API base URLs, Sentry, GTM, Android app
  download, and Android TV app download environment variable names.
- Checked-in environment/config files contain credential-looking Sentry values;
  values were not copied into this knowledge base and should be reviewed for
  cleanup/rotation if still valid.

### Unknowns

- exact release approval checklist beyond nightly validation
- exact browser support matrix; current expectation is broad support
- whether PWA support is fully active or only partially active

## TV Website

### Product / Code Name

Carla

### Known Source Repository

- `scrat/carla`

### Description

Simple version of the FilmNet site optimized for TV devices.

Confirmed from source:

- Next.js `11.x` application.
- React `17.x` and TypeScript.
- Server-side rendering is used for home, content listing, content detail,
  category, and playback bootstrap pages.
- Uses spatial-navigation and D-pad-oriented UI code.
- Uses a `lib/v` player submodule pointing to `neptune/v`.

### Target Devices

- TV devices
- browser-based TV environments

### Known Capabilities

- simple TV-oriented design
- simple search
- MP4 playback only
- QR login with SignalR remote authentication
- mobile/OTP login fallback
- home widgets
- content browsing, categories, genres, content details, and cinema online
- bookmarks, continue watching, watch history, and user page
- package/ticket redirect flows
- Android TV app landing/download page

### Notes

- Carla is intentionally simpler than Camila.
- API calls identify the platform as `WebTv`.
- Device login payloads identify the device platform as `web_tv`.
- Source contains both MP4 and HLS playback paths. Primary playback defaults to
  MP4 unless the `filmNetPlayerTechConfig` cookie selects HLS; trailer playback
  defaults to HLS. In production, HLS is turned off and MP4-only remains the
  intended product rule for older device compatibility.
- Carla shares backend APIs with Camila through Scrat `Api.Public`.
- Carla is active in production at `tv.filmnet.ir`.
- Carla's SignalR remote-authentication endpoint is owned by Scrat WebSocket.
- The `neptune/v` player submodule is shared by Camila and Carla.
- Checked-in environment/config files contain credential-looking Sentry values;
  values were not copied into this knowledge base and should be reviewed for
  cleanup/rotation if still valid.

### Unknowns

- release and deployment ownership
- exact supported TV browser/device list
- exact matrix of older/newer TV browser behavior

## Android App

### Description

FilmNet Android application for mobile and tablet devices.

Confirmed source repository:

- `scrat/indra`

Confirmed from source:

- Native Android application in the `app` module.
- Kotlin/Java Gradle Android app.
- Uses Retrofit/OkHttp, ExoPlayer, Room, WorkManager, Firebase
  Analytics/Messaging, Sentry, Metrix, and shared internal libraries.
- Observed FilmNet mobile flavor version: `1.11.30`, version code `3067`.

### Target Devices

- Android mobile phones
- Android tablets

### Known Capabilities

- mobile/tablet playback
- offline viewing
- notifications
- in-app update
- user authentication with OTP/password/session handling
- profile and profile PIN flows
- content browsing, search, categories, live/TV channels, cinema online, and
  video detail flows
- subscriptions/packages, tickets, transactions, support, bookmarks, watch
  history, and continue watching
- ExoPlayer-based playback
- offline download manager and offline video player

### Distribution Markets

- Cafe Bazaar
- Myket
- Netbox
- Homa

Source-confirmed Gradle/store flavors:

- `noStore`
- `googlePlay`
- `cafeBazaar`
- `myket`
- `huawei`

Source also contains `plaan` variants and commented/legacy-looking Charkhoneh
support.

Currently active/reported distribution channels:

- Cafe Bazaar
- Myket
- Huma/Homa
- gPlus
- SamElectronic
- Huawei
- Netbox

Operational notes:

- Store/flavor selection is also represented in backend API headers through the
  `Store` value.
- Android supports forced or optional update popups.
- Official Android support policy is Android 6 and above.
- Android/Android TV releases are manually exported and uploaded to stores and
  the website, with separate CI/CD build pipelines per market.

### Unknowns

- whether offline viewing uses DRM or encrypted local storage
- active package names for each store

## Android TV App

### Description

FilmNet app installed on TV or Android box devices.

Confirmed source repository:

- `scrat/indra`

Confirmed from source:

- Native Android TV application in the `tv` module.
- Kotlin/Java Gradle Android app.
- Uses AndroidX Leanback, TV Provider, ExoPlayer, Retrofit/OkHttp, Firebase
  Messaging, Sentry, Metrix, Room, WorkManager, and shared internal libraries.
- Observed FilmNet TV flavor version: `1.9.25`, version code `10083`.

### Target Devices

- Android TV devices
- Android boxes

### Known Capabilities

- TV-device app experience
- Leanback launcher support
- home, search, categories, profile, video detail, live, cinema online, player,
  sign-in, package, QR/remote access, profile picker/PIN/reset, and update flows
- TV launcher/channel/recommendation integration
- Android TV playback through ExoPlayer

### Distribution / Store Flavors

Source-confirmed Gradle/store flavors:

- `noStore`
- `gPlus`
- `googlePlay`
- `cafeBazaar`
- `charkhoneh`
- `myket`
- `samElectronic`
- `huawei`
- `huma`

Operational notes:

- `huma` is the Homa distribution channel.
- Android TV support policy is Android 6 and above.
- Store/flavor selection is represented in backend API headers through the
  `Store` value.
- KMP is planned to replace Android mobile, Android TV, and iOS when complete.
  The real KMP source now lives in `github/benjimkh/Filmnet-KMP`, not the
  earlier GitLab placeholder.

### Unknowns

- exact supported device/vendor list
- active package names for each store
- whether Netbox has a separate code flavor, separate repo, or different
  distribution process
- whether checked-in TV Firebase/Sentry/Gradle credential-looking values should
  be removed and rotated

## iOS App

### Description

FilmNet iOS application.

### Known Source Repository

- `github/benjimkh/Filmnet-KMP`

### Current Status

- legacy iOS codebase exists
- new iOS app is being rewritten with KMP/SwiftUI, which is planned to become
  the cross-platform codebase for Android, Android TV, and iOS
- legacy iOS app will be replaced when KMP is complete
- the previous `filmnet-v2/filmnet-mobile-kmp` GitLab URL was incorrect for
  source discovery; implementation details should be taken from the GitHub repo

### Known Capabilities

- iOS app experience
- SwiftUI app shell
- shared KMP auth, session, storage, network, localization, analytics, image
  cache, player, download, validation, and model foundations
- home, category, search, bookmarks, user activity/watch history, downloads,
  player, and video-detail surfaces
- deep-link/navigation coordination
- profile/authentication flows
- VAST ad player package integration path
- production/nightly API environment support
- iOS framework build scripts and optional IPA export path through the mobile
  distribution script

### Related KMP Targets

Confirmed from the GitHub repository:

- `apps/androidMobileApp`
- `apps/androidTVapp`
- `apps/iosApp`
- `apps/tvOSApp`
- `apps/webApp`

The Android mobile app package ID in the KMP repo is `ir.filmnet`. The Android
TV package ID is `ir.filmnet.tv`.

### Unknowns

- release timeline
- App Store release process
- feature parity status with Android and website
- whether tvOS and web/WASM are intended production targets or experimental
- final production observability stack for KMP clients
- final market/store flavor strategy for replacing Indra Android builds

## Campaign Landing Pages

### Custom Landing

Confirmed source repository:

- `filmnet-v2/custom-landing`

Confirmed from source:

- Next.js `15.x` campaign frontend.
- React `19.x` and TypeScript.
- Shahgol/Festival registration flow using OTP.
- Uses `NEXT_PUBLIC_API_BASE_URL` for `/festival/*` endpoints.
- Stores `phone`, `ttl`, and `access_token` cookies client-side.
- Displays a participant registration number after OTP verification.
- Dockerized standalone Next.js deployment with `/api/health`.

Known capabilities:

- campaign landing page
- mobile-number entry
- OTP request and OTP verification
- participant-code display
- route guard based on `access_token` cookie

Unknowns:

- whether the Shahgol campaign is active, historical, or reusable
- backend owner for `/festival/*` endpoints
- production URL and lifecycle owner
- token/cookie security policy
- campaign anti-abuse/rate-limit controls

## Cross-Client Open Questions

- Which capabilities must be consistent across Camila, Carla, Android, Android
  TV, and iOS?
- Which client is source-of-truth for UX behavior when platforms differ?
- Which search backend is used by each client in production?
- Which clients support MP4, HLS, or both?
- Which clients support subtitle/audio-track selection? Currently this is tied
  to HLS-capable playback.
- Which clients support multiple profiles, watch history, favorites, and
  continue watching?
- Which clients support VAST/VMAP advertising in production?
- Which clients support offline viewing beyond Android mobile?
- Which clients support push notifications beyond Android mobile and Android TV?
- Which clients support in-app update and through which mechanism?
