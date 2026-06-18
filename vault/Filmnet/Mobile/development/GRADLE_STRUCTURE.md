---
tags:
  - filmnet
  - mobile
aliases:
  - "GRADLE STRUCTURE"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/GRADLE_STRUCTURE.md
source_sha: f674e45fe9c4f3cadbedd6129f35ed9d0aed3cc5edacb64791f270df4f529817
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Gradle structure (AGP 9 / JetBrains KMP)

## Application vs shared logic

| Module | Plugin | Role |
|--------|--------|------|
| `apps/androidMobileApp` | `com.android.application` | **Only** Android phone app entry; APK/AAB, signing, `Application` |
| `apps/androidTVApp` | `com.android.application` | TV app entry (when used) |
| `features/*`, `core/*` | `com.android.library` + KMP | Shared Kotlin; **no** `com.android.application` |
| `core:shared` | KMP + framework export | iOS `Shared` framework aggregation |

There is **no** `com.android.application` inside any `features:*` or `core:*` multiplatform module (verified in repo Gradle scripts).

## Naming clarity

- **`androidMobileApp`** — platform shell (Compose, navigation, DI init, `FilmnetApplication`).
- **`core:shared` / `features:*`** — shared business logic (historically “sharedLogic”; prefer `features` + `core` in docs and imports).

## AGP 9 notes

- Keep the application module thin: UI, navigation, platform DI bootstrap, and `BuildConfig` only.
- Prefer `androidLibrary` on KMP modules; use the default Kotlin hierarchy template (`applyDefaultHierarchyTemplate()`).
- When upgrading AGP, validate: `androidMobileApp` → `core:shared` → feature modules compile and iOS `link*Framework*` still succeed.

See also [`MODULE_BOUNDARIES.md`](../architecture/MODULE_BOUNDARIES.md) and [`DEVELOPMENT_GUIDELINES.md`](../../DEVELOPMENT_GUIDELINES.md).
