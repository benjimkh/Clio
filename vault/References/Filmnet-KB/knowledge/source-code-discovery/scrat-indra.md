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
  - "scrat-indra"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/scrat-indra.md
source_sha: 7956ff165c2c0d74c9185db033e95c26756eb905e992ddda946043c8aeda09be
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: scrat/indra

## Repository

- namespace: `scrat`
- repository: `indra`
- local path: `source-repos/scrat/indra`
- inspected branch: `master`
- scan type: read-only source inspection
- scan status: initial scan completed

## High-Level Classification

Indra is a multi-module Android codebase for FilmNet mobile and Android TV
clients.

Confirmed modules:

- `app`: Android mobile application.
- `tv`: Android TV application.
- `core`: shared Android domain/network/data module.
- `libraries:player`: shared ExoPlayer-based player library.
- `libraries:downloadmanager`: shared offline/download manager library.
- `libraries:ui`: shared UI helpers/components.
- `libraries:messageview`: shared message view component.

## Technology Stack

Confirmed:

- Gradle multi-module Android project.
- Kotlin and Java.
- Android Gradle Plugin `4.1.x`.
- Kotlin `1.7.x`.
- Data Binding and View Binding.
- Android Navigation component with Safe Args.
- Retrofit, OkHttp, Gson, coroutine call adapter.
- ExoPlayer `2.16.x`.
- Room and WorkManager.
- Firebase Analytics and Firebase Messaging.
- Sentry Android.
- Metrix analytics/attribution.
- Glide.
- AndroidX Leanback and TV Provider in the `tv` module.

## Mobile Android App

Confirmed:

- `app` module builds the FilmNet mobile Android application.
- Application ID logic resolves FilmNet mobile variants to `ir.filmnet.android`
  style package names.
- Current FilmNet mobile flavor version observed in source: `1.11.30`, version
  code `3067`.
- Server flavors exist for `master`, `nightly`, and `stage`.
- Store flavors include `noStore`, `googlePlay`, `cafeBazaar`, `myket`,
  `huawei`, and commented/legacy-looking Charkhoneh-related support.
- Source directories also include `plaan` and `plaanGooglePlay*` variants.
- Mobile app manifest includes internet/network, notification, legacy external
  storage, file provider, Firebase Messaging service, SMS Retriever receiver,
  deep links, Sentry metadata, and Metrix metadata.
- Mobile navigation includes splash, sign-in/password/OTP/session flows, home,
  search, categories, live/TV channels, profile, profile picker/PIN/reset,
  tickets, bookmarks, purchased videos, subscriptions, transactions, support,
  watch history, continue watching, packages, cinema online, video detail,
  player, offline player, downloads, and update screens.

## Android TV App

Confirmed:

- `tv` module builds the FilmNet Android TV application.
- Application ID logic resolves FilmNet TV variants to
  `ir.filmnet.android.tv` style package names.
- Current FilmNet TV flavor version observed in source: `1.9.25`, version code
  `10083`.
- Server flavors exist for `master`, `nightly`, and `stage`.
- Store flavors include `noStore`, `gPlus`, `googlePlay`, `cafeBazaar`,
  `charkhoneh`, `myket`, `samElectronic`, `huawei`, and `huma`.
- TV manifest requires Leanback support and declares launcher/Leanback launcher
  entry points.
- TV manifest includes microphone, TV launcher/EPG, boot, install package, and
  storage-related permissions.
- TV app includes home launcher integration through TV Provider receivers and
  recommendation services.
- TV navigation includes splash, home, search, categories, profile, video
  detail, live, artist/tag/category detail, cinema online, player, sign-in,
  packages, QR/remote access style flows, profile picker/PIN/reset, update, and
  other TV-oriented screens.

## API Integration

Confirmed:

- Mobile and TV use Retrofit/OkHttp against `BuildConfig.URL_BASE`.
- Server flavor base URLs are configured through Gradle `buildConfigField`
  values for production/master, nightly, and stage.
- Hub URL base values are configured through Gradle for remote-authentication/
  SignalR-style flows.
- Mobile requests send platform header value `Android`.
- TV requests send platform header value `AndroidTv`.
- Requests include store, client identifier, build number, version number,
  device ID, user ID when available, bearer authorization when available, and
  profile token when available.

Confirmed API domains used across shared/mobile/TV code:

- startup/client configuration
- widgets and personal/home widgets
- categories, tags, artists, video lists, filters, search
- content detail and content aggregate
- comments and comment submission
- bookmarks
- video artists and seasons
- HLS/live/playback URL fetches
- playback reporting
- live content and live playback reporting
- cinema online
- current user and user IP/net info
- user profile CRUD, profile switching, profile PIN, delete/reset PIN OTP flows
- popup/system messages
- sign-in approaches, OTP, password login, session killing, sign out
- FCM notification token update
- likes/dislikes/ratings/votes
- tickets
- subscriptions, packages, subscription validation, discounts, wallet increase,
  and purchase approaches
- cinema online ticket purchase
- watch history and continue watching
- TV channel widgets
- survey groups/surveys
- remote access / QR login for TV

## Playback / Offline

Confirmed:

- Shared player library uses ExoPlayer.
- Player code references HLS media sources and progressive media sources.
- Mobile player supports playback progress reporting, manual quality/sound/
  subtitle/playback-speed configuration, next episode behavior, and profile/
  authorization handling.
- Mobile app contains an offline download flow with Room-backed downloaded movie
  data, WorkManager workers, notifications, pause/resume/stop style download
  manager code, and offline video player screens.
- TV app uses ExoPlayer with Leanback/media-session integrations.

## Notifications / Analytics / Observability

Confirmed:

- Mobile and TV apps include Firebase Messaging services.
- Mobile initializes Firebase Analytics and sets store/client/version user
  properties.
- Mobile and TV initialize Metrix with store/client/version attributes.
- Mobile and TV initialize Sentry Android with default PII enabled.
- Sentry Gradle plugin is enabled for both mobile and TV modules.

## Distribution / Flavors

Confirmed store/source flavor names:

- Mobile: `noStore`, `googlePlay`, `cafeBazaar`, `myket`, `huawei`.
- TV: `noStore`, `gPlus`, `googlePlay`, `cafeBazaar`, `charkhoneh`, `myket`,
  `samElectronic`, `huawei`, `huma`.

Needs validation against product/market knowledge:

- Earlier human-provided market list included Cafe Bazaar, Myket, Netbox, and
  Homa. Source uses `huma` for TV and does not clearly show `netbox` in Gradle
  flavor names.

## Security / Secret Handling

Credential-looking values were observed in source-controlled files, including:

- JitPack/auth token configuration in Gradle properties.
- Sentry DSN/resource values in Gradle files.
- Firebase `google-services.json` files with API-key/client metadata.
- Market/in-app purchase public-key style values.

Values were not copied into this knowledge base. These should be reviewed with
DevOps/security for removal from git history and rotation/reissue where
appropriate.

## Tests / Verification

Observed:

- Gradle test dependencies exist for JUnit, Mockito, MockK, Robolectric, AndroidX
  test, and Espresso.
- No source test files were found in the inspected `app`, `tv`, or `core` test
  directories during this pass.

Not run during this scan:

- Android/Gradle build and tests were not run as part of this read-only
  discovery pass.

## Inferred

- `scrat/indra` likely owns the currently maintained legacy/native Android
  mobile and Android TV applications.
- The mobile app is the source-confirmed implementation for offline viewing.
- Android TV app may overlap product surface with `scrat/carla`, but as native
  Android TV rather than browser TV.
- The mobile and TV apps likely consume the same public backend API family as
  Camila/Carla with platform-specific headers.

These inferences need team validation before being treated as architecture
facts.

## Needs Validation

- Is `scrat/indra` the active production Android mobile and Android TV codebase,
  or is part of it legacy?
- How does Indra relate to the near-finished KMP rewrite mentioned for iOS and
  any future shared mobile architecture?
- Which store flavors are actively released today?
- Where do Netbox and Homa fit relative to the source flavor names?
- Is `huma` the same distribution channel as Homa?
- Which package names are currently active in each Android market?
- Which payment/in-app purchase paths are active for Cafe Bazaar, Myket, Huawei,
  and other store variants?
- Which backend owns each API domain consumed by the apps?
- What are the official release, signing, and approval processes for mobile and
  Android TV?
- What is the supported Android/Android TV OS and device matrix?
- Is Sentry default PII collection intentionally enabled?
- Should checked-in secret/configuration values be removed and rotated?
- What is the official automated test strategy for the Android clients?
