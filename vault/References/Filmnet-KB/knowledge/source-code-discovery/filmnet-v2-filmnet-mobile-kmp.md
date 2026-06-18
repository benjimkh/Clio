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
  - "filmnet-v2-filmnet-mobile-kmp"
created: 2026-06-11
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: filmnet-kb
source_repo: filmnet-knowledge
source_path: knowledge/source-code-discovery/filmnet-v2-filmnet-mobile-kmp.md
source_sha: db314287f4187c1ac41b30d280edf6f86c6de1c88c4f50e0e771f88af3906792
synced_at: 2026-06-11T16:27:42+00:00
upstream_status: active
clio_mirror: true
---

# Source-Code Discovery: GitHub benjimkh/Filmnet-KMP

## Repository

- URL: `git@github.com:benjimkh/Filmnet-KMP.git`
- Local path: `source-repos/github/benjimkh/Filmnet-KMP`
- Previous incorrect placeholder URL:
  `https://git.scratnet.com/filmnet-v2/filmnet-mobile-kmp`
- Scan status: implementation source found and scanned on `main`
- Latest inspected commit: `d6f1eb9 fix(ios): push profile from home stack; larger player logo; watch history date`
- Scan date: 2026-05-16

## High-Level Classification

`Filmnet-KMP` is the real FilmNet Kotlin Multiplatform repository for the
mobile rewrite. It contains Android mobile, Android TV, iOS SwiftUI, tvOS, and
web/WASM app targets, plus shared Kotlin core, feature, design-system, and
player/download modules.

The earlier `filmnet-v2/filmnet-mobile-kmp` GitLab repository was only a
placeholder during the first scan and should not be treated as the source of
truth for KMP implementation details.

## Confirmed From Repository

- Kotlin Multiplatform project using Kotlin `2.2.20`, Compose Multiplatform
  `1.9.0`, Android Gradle Plugin `8.11.2`, compile SDK `36`, min SDK `24`, and
  target SDK `36`.
- Shared modules include:
  - `core:shared`
  - `core:models`
  - `core:network`
  - `core:storage`
  - `core:session`
  - `core:auth`
  - `core:validation`
  - `core:localization`
  - `core:accessibility`
  - `core:analytics`
  - `core:imagecache`
  - `core:player`
  - `core:download`
- Design-system modules include:
  - `designSystem:theme`
  - `designSystem:typography`
  - `designSystem:spacing`
  - `designSystem:icons`
  - `designSystem:components`
- Feature modules include:
  - `home`
  - `category`
  - `categoryDetail`
  - `artistDetail`
  - `user-activity`
  - `search`
  - `videoContentDetail`
  - `bookmark`
- App modules include:
  - `apps:androidMobileApp`
  - `apps:androidTVapp`
  - `apps:iosApp`
  - `apps:tvOSApp`
  - `apps:webApp`
- VAST ad player packages exist for both Android and iOS:
  - `packages:android:vast-ad-player`
  - `packages/ios/VastAdPlayer`
- Shared networking uses Ktor and Koin-based dependency injection.
- API environments observed in source include production
  `https://filmnet.ir/api-v2` and nightly `https://api-public.fnightly.com`.
- Client headers are modeled through a shared `HeaderProvider`, including
  platform, store, client identifier, build number, version number, device ID,
  user ID, authorization, profile token, and profile ID.
- Android mobile app package namespace/application ID is `ir.filmnet`.
- Android TV app package namespace/application ID is `ir.filmnet.tv`.
- Android mobile app has `production` and `staging` API flavors.
- Android mobile release outputs include Play Store AAB, website APK, staging
  APK, and optional store-named APK copies.
- Release signing can use `keystore.properties` locally or GitHub Actions
  secrets; release falls back to debug signing if signing is not configured.
- GitHub Actions runs Detekt on pull requests and pushes to `main`.
- GitHub release-distribution workflows build Android release artifacts and
  Wasm web artifacts on `release` branches/tags.
- The distribution script can optionally export an iOS IPA on macOS using
  `xcodebuild`.
- iOS app is SwiftUI-based and integrates the shared Kotlin framework through
  the KMP shared modules.
- iOS source includes app, auth/profile, home, search, category, bookmarks,
  downloads, player, user activity, video detail, deep link, image cache,
  theme, localization, and performance monitoring code.
- tvOS source and an Xcode project are present, but production status still
  needs validation.
- Documentation exists for architecture, iOS, player, image cache, network,
  validation, localization, deeplinking, and development guidelines.

## Capabilities Observed In Source

- Android mobile and tablet client.
- Android TV client.
- iOS SwiftUI client.
- Candidate tvOS client.
- Candidate web/WASM client.
- Shared auth, session, storage, network, localization, analytics, image cache,
  player, download, validation, and accessibility foundations.
- Home, category, search, bookmark, user activity, video detail, and artist
  detail feature areas.
- Offline/download-related shared modules and iOS download screens.
- AVPlayer-based iOS player surfaces and Media3/ExoPlayer Android dependencies.
- VAST support on Android and iOS packages.
- Shared startup-info flow from `/client/startup-info`.
- Production/nightly API environment switching.
- Detekt static analysis and pre-commit/verification tasks.

## Security And Hygiene Notes

- The cloned repository contains scratch curl/example files with
  credential-looking or token-like values. Those values were not copied into the
  knowledge base and should be formally reviewed before the repo becomes a
  production source-of-truth dependency.
- Shared header/debug logging prints token prefixes in some inspected paths;
  confirm whether this is acceptable for production builds.

## Needs Validation

- Whether all targets are intended production targets or whether tvOS/web/WASM
  are experimental.
- Exact production readiness and release timeline for replacing `scrat/indra`
  and the legacy iOS codebase.
- Feature parity status versus current Android, Android TV, Camila, and Carla
  clients.
- Which app stores/markets the KMP Android mobile artifacts will target.
- Whether Netbox/Homa/Cafe Bazaar/Myket require separate flavors or only
  store-named artifact copies.
- Final App Store/TestFlight process and signing ownership for iOS.
- Final Android signing and upload ownership by market.
- Whether offline viewing uses DRM, encryption, or local protected storage in
  the KMP implementation.
- Production observability stack for the KMP clients: Sentry, Firebase, Metrix,
  or another standard.
- Test coverage expectations beyond Detekt and unit-test tasks.
