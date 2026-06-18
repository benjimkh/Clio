---
tags:
  - filmnet
  - tech
aliases:
  - "MODULE BOUNDARIES"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/MODULE_BOUNDARIES.md
source_sha: 568798a70af7db9abcede240896f77ef102097915c3dc03373a5df80bc792df6
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Module boundaries

**Status:** Living document (2026-05). Use with [`CLEAN_ARCHITECTURE_STANDARDS.md`](CLEAN_ARCHITECTURE_STANDARDS.md) and [`ARCHITECTURE_REFACTORING_PLAN.md`](ARCHITECTURE_REFACTORING_PLAN.md).

---

## Layering

```text
apps/*          → Compose / SwiftUI, navigation hosts, platform-only UI
features/*      → ViewModels, use cases, feature APIs (bounded contexts)
core/*          → Network, models, session, player, download, validation
designSystem/*  → Tokens and shared UI primitives
```

**Dependency rule:** `apps` → `features` + `core` + `designSystem`. `features` → `core` only (not other features, except documented exceptions). `core` modules do not depend on `features` or `apps`.

---

## Module map

| Module | Responsibility | Consumers |
|--------|----------------|-----------|
| `core:models` | DTOs, navigation models, deep links | All |
| `core:network` | Ktor client, API plumbing | Features, auth, commerce |
| `core:session` | Tokens, session lifecycle | auth, features |
| `core:auth` | Login, OTP, profiles, password, avatars | Apps, features |
| `features:commerce` | Packages, subscriptions, wallet, purchases | Apps, `videoContentDetail` |
| `core:player` | `PlayerInterface`, Media3 factory (Android), AVPlayer skeleton | Apps (target); exported via `shared` |
| `core:vast` | VAST/VMAP parse, tag fetch, beacons; Android ad overlay | `core:player`, `core:shared`, Android/iOS players — see [`VAST_MODULE.md`](../player/VAST_MODULE.md) |
| `features:home` | Home feed (reference clean arch) | Apps |
| `features:search` | Search filters + results | Apps |
| `features:videoContentDetail` | Detail, cinema ticket, playback URLs | Apps |
| `core:shared` | Koin bootstrap, iOS `Shared` framework aggregator | iOS, Android apps |

---

## Player (`core:player`)

| Item | Detail |
|------|--------|
| **Gradle** | `:core:player` in `settings.gradle.kts` |
| **Contract** | `PlayerInterface`, `PlayerFactory`, `PlaybackState` |
| **Android implementation** | `Media3PlayerFactory` (HLS/MP4/offline) — shared with app UI |
| **App UI today** | `FilmnetPlayerScreen` in `androidMobileApp` (Compose controls) |
| **iOS today** | `VideoPlayer.swift` + `VastKmpMapping` (parse) + `VastAdPlayer` SPM (playback) — not yet on `PlayerInterface` |
| **VAST** | `core:vast` — [`docs/player/VAST_MODULE.md`](../player/VAST_MODULE.md) |
| **Integration status** | Phase 1–1.5: `playerModule`, `androidPlayerModule`, and `iosPlayerModule` registered in `getPlatformModules()`. Phase 2: wire app UI to `PlayerInterface` (Android `FilmnetPlayerScreen`, iOS `VideoPlayer.swift`). Phase 3: slim duplicate player code in apps. |

See [`docs/player/INTEGRATION_WHEN_READY.md`](../player/INTEGRATION_WHEN_READY.md).

---

## Commerce (`features:commerce`)

Extracted from `core:auth` (packages, billing, wallet, subscriptions).

| In commerce | Stays in auth |
|-------------|----------------|
| `PackagesViewModel`, purchase/subscription APIs | `AuthViewModel`, login, OTP, profiles |
| `PurchaseApproach`, checkout URL providers | `ProfileRepository`, session |
| Wallet / subscription list VMs | Password, avatars, kill sessions |

**Backward compatibility:** `ir.filmnet.auth` typealiases point to `ir.filmnet.features.commerce` (deprecated). Prefer new imports in Kotlin/Swift.

---

## Anti-patterns to avoid

1. **Feature → feature** — e.g. `search` → `category` (removed; use `core:models` for shared filter types).
2. **Commerce in auth** — new billing code goes in `features:commerce`.
3. **Duplicate player** — new playback logic belongs in `core:player`, not a second ExoPlayer helper in the app.
4. **God `core:shared`** — prefer explicit `implementation(projects.features.*)` in apps when adding new features.

---

## Reference implementation

`features/home` — `data/` → `domain/` → `viewmodel/` → `di/` → `router/`.
