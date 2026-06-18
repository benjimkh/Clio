---
tags:
  - filmnet
  - mobile
  - development
categories:
  - teams
  - mobile
  - development
aliases:
  - "IOS DEVELOPMENT"
created: 2026-06-14
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/IOS_DEVELOPMENT.md
source_sha: 9039148af64380c73bb5c602fdcaa235534befd59e960c969220f90474f50c1e
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# iOS development (`apps/iosApp`)

**Hub:** [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)  
**Client context:** [docs/kb/CLIENT_APPS.md](../kb/CLIENT_APPS.md)

---

## Stack

- **SwiftUI** views in `apps/iosApp/iosApp/`
- **`*ViewModelWrapper`** classes around Kotlin ViewModels from the **Shared** framework
- **`@EnvironmentObject`** for shared deps (e.g. `LanguageManagerWrapper`, `DeepLinkCoordinator`)

---

## Shared framework rebuild (required)

After **any** shared Kotlin change used from Swift:

```bash
./apps/iosApp/build-framework.sh
```

Or build from Xcode (runs the same script when `OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED` is not set).

Framework output: `apps/iosApp/Frameworks/Shared.framework` (from `core/shared`).

---

## Design system

Use **`FilmnetTheme`**, **`FilmnetSpacing`**, **`.filmnetTypography`** — they bridge **Shared** `designSystem` modules.

Full rules (parity with Android): **[docs/standards/DESIGN_SYSTEM_ENFORCEMENT.md](../standards/DESIGN_SYSTEM_ENFORCEMENT.md)**.

**String keys in Swift:** use `StringKey.SettingsRenewSubscription()` style (flattened names), not nested `StringKey.Settings.*`.

---

## Deep links

- **`DeepLinkCoordinator`** — pending routes until shell is ready
- Parser shared with Android: **`AppDeepLinkParser`** in `core/models`
- Tab consumers: **`FilmnetDeepLinkConsumer`** on Home / Search / Categories

See [docs/deeplinking/DEEP_LINKING.md](../deeplinking/DEEP_LINKING.md).

---

## ViewModel wrapper pattern

Each screen typically has a Swift wrapper that:

1. Resolves the Kotlin ViewModel from Koin via `IosViewModelStoreOwner` + factory
2. Collects `viewModel.state` with `FlowHelpersKt.collectFlow`
3. Publishes to `@Published` on the main queue

Example (language strings): see [IOS_DEVELOPMENT.md § LanguageManager wrapper](#languagemanager-wrapper) below.

Reference wrappers: `HomeViewModelWrapper`, `PackagesViewModelWrapper`, `VideoContentDetailViewModelWrapper`, etc.

---

## Performance & RTL

- **[docs/standards/IOS_PERFORMANCE_RULES.md](../standards/IOS_PERFORMANCE_RULES.md)** — mandatory (main thread, images, lists)
- **[docs/ios/RTL_INTEGRATION.md](../ios/RTL_INTEGRATION.md)** — layout direction with `LanguageManagerWrapper`

---

## UI tests

**[docs/ios/UI_TESTS_SETUP.md](../ios/UI_TESTS_SETUP.md)**

---

## Live Activity / Dynamic Island (VOD playback)

**Scope:** in-progress VOD only (not WidgetKit continue-watching discovery, not live TV browse badges).

| Surface | API | When |
|---------|-----|------|
| Dynamic Island + lock-screen card | ActivityKit (`FilmnetPlaybackAttributes`) | Main content playing; hidden during pre-roll/mid-roll ads |
| Home / lock-screen widgets | WidgetKit (`FilmnetWidgets`) | Continue watching & recommendations |
| Inline video overlay | PiP (`AVPictureInPictureController`) | Fallback when Live Activities disabled in Settings |

**Code map**

- Shared attributes + App Group commands: `apps/iosApp/WidgetShared/FilmnetPlaybackAttributes.swift`, `PlaybackCommandBridge.swift`, `PlaybackLiveActivityIntents.swift`
- Extension UI: `apps/iosApp/FilmnetWidgets/PlaybackLiveActivityViews.swift`
- Main-app coordinator + Now Playing: `apps/iosApp/iosApp/Common/LiveActivity/`
- Player hooks: `LandscapePlayerViewController` in `VideoPlayer.swift`

**Policy:** when `ActivityAuthorizationInfo().areActivitiesEnabled`, auto-PiP on background is skipped; transport uses Live Activity App Intents + `MPRemoteCommandCenter`. Manual PiP remains available from in-player chrome.

**Manual QA (physical device recommended)**

1. Play entitled VOD → background app → compact Island shows elapsed time.
2. Long-press Island → expanded layout with poster, ±10s, play/pause.
3. Tap Island body → app opens on same title (`contentAutoPlay` deep link).
4. Disable Live Activities in Settings → repeat; auto-PiP should behave as before.
5. Pre-roll ad → no Live Activity until main content starts.

Requires `NSSupportsLiveActivities` on app + widget extension (`Info.plist`).

---

## Player — subtitles, audio, accessibility flags

**Canonical doc:** [docs/player/STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md)

| Topic | iOS code |
|-------|----------|
| Subtitle menu (BCP-47 + legacy `te`/`tt`) | `PlayerSubtitleTrackPersianLabel.swift` |
| Audio menu (`mai` → default) | `PlayerAudioTrackPersianLabel.swift`, `PlayerTrackLabelBridge.swift` |
| Shared KMP resolver | `FilmnetPlayerTrackLabelResolver` (Shared framework) |
| Detail flags (`has_deaf_subtitle`, `silent_film`) | `TagsAndFlagsSection.swift`, `ContentFlagLabel.swift` |
| Original title line | `TitleSection.swift` (`original_name`) |
| Player shell | `VideoPlayer.swift` / `LandscapePlayerViewController` |

After changing KMP track-label or flag strings: `./apps/iosApp/build-framework.sh`.

---

## Toolbar glass capsules (iOS 15–25 vs 26)

Home **Login/Register** and hero **video-detail back** use `FilmnetGlassCapsuleButton` / `FilmnetGlassCapsuleNavIconButton` (`filmnetGlassCapsuleChrome()` in `GlassSurfaceModifier.swift`) so frosted pills match Android and do not rely on iOS 26 Liquid Glass alone.

On **iOS 26+**, toolbar items set `.sharedBackgroundVisibility(.hidden)` so the system does not stack a second glass bubble on top of our capsule.

---

## Simulator: red `rdar:45025538` bar (12 / 13 mini)

If the simulator shows a red status bar labeled `rdar:45025538`, that is a **known Apple Simulator bug** on iPhone **12 mini** and **13 mini**, not the app.

```bash
./scripts/fix-simulator-rdar-45025538.sh --boot-fallback
```

Details and other workarounds: **[docs/ios/SIMULATOR_RDAR_45025538.md](../ios/SIMULATOR_RDAR_45025538.md)**.

---

## LanguageManager wrapper

```swift
class LanguageManagerWrapper: ObservableObject {
    @Published var currentLanguage: Language
    var home: String { languageManager.getString(key: StringKey.NavigationHome()) }
}
```
