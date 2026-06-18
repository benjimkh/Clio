---
tags:
  - filmnet
  - general
categories:
  - teams
  - general
aliases:
  - "CLIENT APPS"
created: 2026-06-14
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: root
source_repo: filmnet-kmp
source_path: docs/kb/CLIENT_APPS.md
source_sha: 13c1a8a9f75d9da463152aee1b8c25c276e97a714e1c58ab9ba136a5dc09cfcf
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet client apps (Filmnet-KMP) — internal KB

**Scope:** Client-side Kotlin Multiplatform monorepo (Android, iOS, TV). Does **not** own Filmnet backend APIs, CDN, or store consoles.

**Repo:** `Filmnet-KMP` · **Guidelines:** [`DEVELOPMENT_GUIDELINES.md`](../../DEVELOPMENT_GUIDELINES.md), [`docs/development/`](../development/), [`docs/README.md`](../README.md)

---

## 1. What systems/services does your team own?

| System | Platform | In repo |
|--------|------------|---------|
| **Android mobile app** | Phone/tablet | `apps/androidMobileApp` |
| **Android TV app** | TV | `apps/androidTVapp` |
| **iOS app** | iPhone/iPad (SwiftUI) | `apps/iosApp` |
| **Shared KMP libraries** | All clients | `core/*`, `features/*`, `designSystem/*` |
| **VAST ads** | `core:vast` + iOS playback SPM | `core/vast`, `packages/ios/VastAdPlayer` — see [VAST_MODULE.md](../player/VAST_MODULE.md) |

**Not owned here (consumers only):** Filmnet REST API (`filmnet.ir/api-v2`, nightly host), media CDN, app stores (Play, App Store, Myket, Cafe Bazaar, etc.).

---

## 2. Per system/service

### Android mobile app (`apps/androidMobileApp`)

| Field | Detail |
|-------|--------|
| **Purpose** | Primary Filmnet phone/tablet client (Compose UI). |
| **Owner** | **Benji** |
| **Main responsibilities** | Tabs (Home, Categories, Search, Profile), navigation to detail/player, offline downloads UI, auth/session shell, flavors, signing, Detekt. Initial screen loads use **shimmer skeletons** (`FilmnetSkeletonComponents.kt`); see [ANDROID_MOBILE_GUIDE.md](../development/ANDROID_MOBILE_GUIDE.md#loading-ui-shimmer-first). |
| **Dependencies** | `:core:shared`, `:core:localization`, `designSystem/*`, Koin, Navigation Compose, Coil, Media3/ExoPlayer, feature ViewModels from `features/*`. |
| **DB/cache/queue** | No server DB. Client: `PreferencesStorage` / secure storage (tokens), Coil disk/memory cache, download module local files. |
| **External integrations** | Filmnet HTTP API; HLS/MP4 playback; release signing via `keystore.properties` / GitHub secrets when configured. |
| **Deployment/runtime** | Flavors: **production** / **staging**. Debug: `./gradlew :apps:androidMobileApp:assembleDebug`. |
| **Production risks** | Wrong API flavor; debug signing if release secrets missing; player/download regressions; home feed image/CDN sizing mismatches. |
| **Common incidents** | Unknown (no runbooks in repo). |
| **Feature areas that affect it** | All `features/*`, profile/auth, `core/player`, `core/download`, localization, theme. |

---

### iOS mobile app (`apps/iosApp`)

| Field | Detail |
|-------|--------|
| **Purpose** | Primary Filmnet iOS client (SwiftUI + **Shared** KMP framework). |
| **Owner** | **Benji** |
| **Main responsibilities** | SwiftUI screens, `*ViewModelWrapper` bridges, CocoaPods workspace, Shared framework build (`build-framework.sh`), RTL/performance rules. |
| **Dependencies** | **Shared** framework, Firebase Analytics on Apple, image cache, VAST package. |
| **DB/cache/queue** | Keychain (secure), UserDefaults (prefs), on-device downloads, image cache. |
| **External integrations** | Same API hosts; App Store via Xcode archive + `ExportOptions.plist` (gitignored). |
| **Deployment/runtime** | Open `iosApp.xcworkspace`; rebuild Shared framework after shared Kotlin changes. |
| **Production risks** | Stale Shared framework; main-thread blocking; session/env switch bugs. |
| **Common incidents** | Unknown. |
| **Feature areas that affect it** | Any `features/*` or `core/*` used from Swift; Auth, Home, Video detail, Downloads, Bookmarks, Watch history. |

---

### Android TV app (`apps/androidTVapp`)

| Field | Detail |
|-------|--------|
| **Purpose** | Lean-back Android TV experience. |
| **Owner** | **Milad**, **Benji**, **Hossein** |
| **Main responsibilities** | TV-optimized UI shell; shares KMP core/features with mobile where possible. |
| **Dependencies** | Same shared stack as mobile. |
| **DB/cache/queue** | Same client storage/cache patterns as mobile. |
| **External integrations** | Same Filmnet API; TV playback stack. |
| **Deployment/runtime** | `./gradlew :apps:androidTVapp:assembleDebug`. |
| **Production risks** | Drift from mobile feature parity; 10-foot UI / focus issues. |
| **Common incidents** | Unknown. |
| **Feature areas** | Home/widgets, navigation, player—when shared modules change. |

---

### Shared KMP — `core/*`, `features/*`, `designSystem/*`

| Field | Detail |
|-------|--------|
| **Purpose** | Shared business logic, API clients, models, localization, player/download abstractions, design tokens. |
| **Owner** | **Benji**, **Milad** |
| **Main responsibilities** | ViewModels, use cases, repositories, `DIHelper`/Koin modules, EN/FA strings, cross-platform contracts. |
| **Dependencies** | Ktor/network → Filmnet API; `storage`, `session`, `auth`; platform modules per OS. |
| **DB/cache/queue** | On-device only (no team-owned server DB). |
| **External integrations** | `https://filmnet.ir/api-v2` (production), `https://api-public.fnightly.com` (nightly). |
| **Deployment/runtime** | Consumed by apps; iOS requires framework rebuild after Kotlin changes. |
| **Production risks** | Breaking API for iOS wrappers; auth/session behavior; player/download contract changes. |
| **Common incidents** | Unknown. |
| **Feature areas** | Any change in `features/*` or `core/*` affects all platforms. |

**Feature modules:** `home`, `category`, `categoryDetail`, `search`, `videoContentDetail`, `bookmark`, `user-activity`, `artistDetail`, `commerce` (packages/billing) — pattern: data → domain → viewmodel → platform UI.

**Player:** `:core:player` owns `PlayerInterface` and `Media3PlayerFactory` (Android). App Compose UI (`FilmnetPlayerScreen`) still hosts controls; iOS uses native `VideoPlayer.swift` until bridged. **HLS track labels** (`mai` / `te` / `tt`, deaf subtitles): [STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md). See [`docs/architecture/MODULE_BOUNDARIES.md`](../architecture/MODULE_BOUNDARIES.md).

---

### VAST ads (`core:vast`)

| Field | Detail |
|-------|--------|
| **Purpose** | KMP VAST/VMAP parse, tag fetch, beacons; Android `VastAdOverlayController`; iOS parse via `Shared` + `VastAdPlayer` SPM for playback. |
| **Doc** | [`docs/player/VAST_MODULE.md`](../player/VAST_MODULE.md) |
| **Legacy** | `packages/android:vast-ad-player`, `packages/ios/VastAdPlayer` — prefer `core:vast` for new work. |
| **Risks** | Tag failures should fail open to main content; see doc for known edge cases. |

---

### Release & CI

**PR / `main` / `develop` CI:** [`.github/workflows/pre-commit-verification.yml`](../../.github/workflows/pre-commit-verification.yml) runs `./gradlew preCommitVerification` (Detekt, design-system checks, mobile file naming, unit tests).

**Local:** pre-commit hook (`git config core.hooksPath .githooks` → same Gradle task). Release distribution workflows remain separate under `.github/workflows/release-distribution*.yml`.

---

## 3. Workflows others should understand

1. **Architecture:** Clean Architecture + MVVM — logic in KMP ViewModels; UI collects state and sends events.
2. **Add a string:** `StringKey` → EN/FA maps → rebuild iOS Shared framework → `LanguageManagerWrapper` on iOS.
3. **Change shared Kotlin for iOS:** Edit KMP → `./apps/iosApp/build-framework.sh` → Xcode build.
4. **Android local run:** `./gradlew :apps:androidMobileApp:installProductionDebug` (or assembleDebug).
5. **API environment switch:** Changes base URL and **clears session** — expect re-login.
6. **Quality gate (current):** Pre-commit Detekt + unit tests per [`docs/standards/DETEKT_GUIDE.md`](../standards/DETEKT_GUIDE.md).
7. **iOS:** Follow [`docs/standards/IOS_PERFORMANCE_RULES.md`](../standards/IOS_PERFORMANCE_RULES.md) for main thread, lists, images.

---

## 4. Missing or unclear information

*(Empty — to be filled as the project matures.)*

---

## 5. Who should approve risky changes?

**Hossein** and **Benji**

Applies especially to: shared KMP breaking changes, auth/session, player/downloads, release/signing, and cross-platform behavior that affects both Android and iOS.
