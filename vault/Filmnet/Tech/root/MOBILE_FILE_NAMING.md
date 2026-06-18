---
tags:
  - filmnet
  - tech
aliases:
  - "MOBILE FILE NAMING"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/standards/MOBILE_FILE_NAMING.md
source_sha: bfedb30ea2253a4f3e8d2049129ee9760786ddf9e9841e7c437ed5a71643c007
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Mobile UI file naming

**Last updated:** 2026-05-17  
**Enforced by:** `./gradlew verifyMobileFileNames` (pre-commit) · patterns in [`detekt-mobile-naming.yml`](../detekt-mobile-naming.yml)

Kotlin UI files under `apps/androidMobileApp` also follow Detekt [`MatchingDeclarationName`](../detekt.yml) when a file exposes a single primary `class` / `object`.

---

## Principles

1. **PascalCase** file names, no snake_case or kebab-case.
2. **Suffix = role** — the filename declares what kind of UI artifact the file is.
3. **Stem = feature** — the prefix matches the screen or feature (`Bookmarks`, `VideoContentDetail`, `AuthOtp`).
4. **Plural parity** — if the screen is plural (`BookmarksView`, `BookmarksScreen`), the ViewModel bridge uses the same stem (`BookmarksViewModelWrapper`, `BookmarksViewModelBindings`).
5. **Co-location** — keep bridges beside their feature package; Auth wrappers live in `features/Auth/ViewModels/` on iOS.

---

## iOS (`apps/iosApp/iosApp`)

| Role | Pattern | Example |
|------|---------|---------|
| SwiftUI screen / full view | `{Feature}View.swift` | `BookmarksView.swift` |
| KMP ViewModel bridge | `{Feature}ViewModelWrapper.swift` | `BookmarksViewModelWrapper.swift` |
| Detail / form section | `{Name}Section.swift` | `CommentsSection.swift` |
| Row / cell | `{Name}Row.swift` | `DownloadingItemRow.swift` |
| Home widget | `{Name}WidgetView.swift` | `PromotedWidgetView.swift` |
| Shared component | `Filmnet{Name}.swift` or `{Name}View.swift` in `Common/Components/` | `FilmnetAlert.swift` |
| View extension | `View+{Name}.swift` | `View+FilmnetFeedbackMessageSheet.swift` |
| Auth VM bridges | `features/Auth/ViewModels/{Name}ViewModelWrapper.swift` | `AuthViewModelWrapper.swift` |

**Allowed legacy bridge names** (do not rename without a dedicated migration): `Theme.swift`, `Typography.swift`, `Spacing.swift` (map to shared design tokens).

---

## Android (`apps/androidMobileApp/.../ir/filmnet/ui`)

| Role | Pattern | Example |
|------|---------|---------|
| Full screen entry | `{Feature}Screen.kt` | `BookmarksScreen.kt` |
| Screen UI split | `{Feature}ScreenUi.kt` | `WatchHistoryScreenUi.kt` |
| Multi-step flow (plural) | `{Feature}Screens.kt` | `ProfileForgotPasswordFlowScreens.kt` |
| KMP ViewModel bridge | `{Feature}ViewModelBindings.kt` | `BookmarksViewModelBindings.kt` |
| Multi-VM bridge (profile hub) | `{Area}ProfileViewModelBindings.kt` | `CommerceProfileViewModelBindings.kt` (several `remember*ViewModel` helpers) |
| Tab / home widget | `{Name}Widget.kt` | `PromotedWidget.kt` |
| Detail section / block | `{Feature}{Part}Section.kt` or `VideoContentDetail{Part}.kt` | `VideoContentDetailComments.kt` |
| Small composable group | `{Feature}{Part}.kt` | `AuthPasswordField.kt` |

Package folders stay **lowercase** (`videocontentdetail`, `useractivity`).

---

## Stem alignment (cross-platform)

| iOS | Android |
|-----|---------|
| `BookmarksView` | `BookmarksScreen` |
| `BookmarksViewModelWrapper` | `BookmarksViewModelBindings` |
| `VideoContentDetailView` | `VideoContentDetailScreen` |
| `SearchView` | `SearchTabScreen` (tab shell; same feature stem `Search`) |

---

## Adding a new screen

1. Pick the feature stem (singular vs plural intentionally).
2. Add iOS `{Stem}View.swift` + `{Stem}ViewModelWrapper.swift` (Auth → under `Auth/ViewModels/`).
3. Add Android `{Stem}Screen.kt` + `{Stem}ViewModelBindings.kt` in the matching `ui/{package}/` folder.
4. Run `./gradlew verifyMobileFileNames`.
