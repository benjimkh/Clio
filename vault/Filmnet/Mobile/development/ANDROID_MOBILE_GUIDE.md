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
  - "ANDROID MOBILE GUIDE"
created: 2026-06-14
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/ANDROID_MOBILE_GUIDE.md
source_sha: 0e6b151fc1cfe78e65898c2dbeae0332550cb476c4b1b11d0c30a5614775bbf6
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Android mobile development (`apps/androidMobileApp`)

**Hub:** [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)  
**Client context:** [docs/kb/CLIENT_APPS.md](../kb/CLIENT_APPS.md)

There is **no** separate `androidMobileShell` — tabs, session layer, and navigation live in **`apps/androidMobileApp`**.

---

## Layering

| Layer | Responsibility |
|--------|----------------|
| `features/*` ViewModels | State, API calls, business rules |
| `apps/androidMobileApp` composables | UI, navigation, collect `StateFlow`, forward events |
| `core/shared` + Koin | DI wiring (`DIHelper.initialize` in `FilmnetApplication`) |

- Use **`koinInject()`** in Compose — not `GlobalContext.get()` in new code.
- **Deep links:** `MainActivity` → `FilmnetDeepLinkCoordinator` → `FilmnetSessionLayer` (`pendingHomeRoute` / profile hub). Parser: `core/models/.../AppDeepLinkParser.kt` (same as iOS `DeepLinkCoordinator`).

---

## Design system (required)

Depend on **`designSystem/theme`**, **`typography`**, **`sizing`**, **`icons`**. Full rules: **[docs/standards/DESIGN_SYSTEM_ENFORCEMENT.md](../standards/DESIGN_SYSTEM_ENFORCEMENT.md)**.

- **Colors:** Android `FilmnetMobileColors`; iOS `FilmnetTheme.Colors` — both from **`ColorScheme` / `GrayShades`** in `:designSystem:theme` (no hex in app UI).
- **Typography:** Android `MaterialTheme(typography = FilmnetTypography)`; iOS `.filmnetTypography` + **`TypographyScale`** via Shared.
- **Spacing:** `Spacing` / `FilmnetSpacing` — no magic `8.dp` / `.padding(16)` in feature UI.
- **Icons:** `filmnetImagePainter` / `FilmnetAssets` — not `ir.filmnet.icons.R` or `Image("FilmnetLogo")`.
- **Strings:** `LanguageManager` + `StringKey`; observe `currentLanguage` for EN/FA.

Enforced by **`detekt-design-system.yml`**, **`./gradlew verifyDesignSystem`**, and pre-commit.

---

## Loading UI (shimmer-first)

For **initial** full-screen / tab loads (empty list), use layout-matched skeletons in  
`apps/androidMobileApp/.../ui/components/FilmnetSkeletonComponents.kt` + **`FilmnetShimmerLayer`**.

**Do not** use a centered **`CircularProgressIndicator`** as the only initial state.

`CircularProgressIndicator` is fine for: pull-to-refresh, pagination, checkout overlay, button loading.

---

## Home images & CDN

See `WidgetFeed.kt` flags and `designSystem/sizing` → `HomeImageSizing` / `HomeWidgetImageDecodeLimits` (Android: `ImageUrl.kt` `?w=`; iOS: `HomeWidgetImageURL.swift`).  
Prefetch: `HomeFeedCoilPrefetch.kt`.

## Home tablet layout

On tablets (`smallestScreenWidthDp >= 600`), home uses **tablet presentation** (denser shelves, capped hero height in portrait, Continue Watching grid). Phones always use the phone layout. Full spec: **[HOME_TABLET_LAYOUT.md](./HOME_TABLET_LAYOUT.md)**. Shared math: `designSystem/sizing` → `HomeWidgetLayout`, `DeviceLayout`.

---

## Checkout (packages / cinema)

- **Google Play Billing** when Play Store is available; otherwise fall back to **web/IPG** (`PackagesViewModel.onInAppBillingUnavailable`, Custom Tabs).
- **Bazaar / Myket:** detect via `FilmnetStoreUtils`; full flavor-specific IAP (Poolakey/Myket) is distribution work — see [docs/kb/CLIENT_APPS.md](../kb/CLIENT_APPS.md).
- Return URLs: `PackagesCheckoutUrlProvider` (platform-specific `android://` / `ios://`).

---

## Force update

After splash, load **`/client/startup-info`** via `GetStartupInfoUseCase` (`core/shared/.../startup`).  
Android shows **`FilmnetAppUpdateOverlay`** when `client_update_info` is force/optional.

---

## Profile / billing screens (legacy parity)

| Legacy | Android route |
|--------|----------------|
| Active subscriptions + unsubscribe | `ActiveSubscriptionsScreen` |
| Purchase history (read-only) | `PurchaseHistoryScreen` |
| Wallet transactions | `WalletTransactionsScreen` |
| Purchased titles | `PurchasedVideosScreen` → API listing `users/_self/purchases` |
| Set password (no password yet) | `ProfileSetPasswordScreen` |

---

## Widget navigation

Shared resolver: `WidgetNavigationMapper` (`core/models`).  
Android bridge: `WidgetNavigationBridge.toFilmnetRoute()`.

Tags and live channels use **`API_LISTING`** (`tags/{id}`, `live-channels/{id}`) — not external browser.

---

## Home-screen widgets (Glance)

**Parity with iOS WidgetKit:** Continue Watching + Recommendations.

| Surface | Path |
|---------|------|
| Glance widgets | `apps/androidMobileApp/.../widget/continuewatching/`, `widget/recommended/` |
| Snapshot sync | `WidgetContinueWatchingSyncCoordinator.kt`, `WidgetRecommendationSyncCoordinator.kt` |
| Lifecycle / auth refresh | `FilmnetWidgetSyncRegistrar.kt` (registered from `FilmnetApplication`) |
| KMP snapshot builders | `DIHelper.buildWidgetContinueWatchingSnapshotJson()` / `buildWidgetRecommendationSnapshotJson()` in `core/shared/src/androidMain/.../DIHelperExtensions.android.kt` |

Snapshots reuse the same KMP JSON models as iOS (`WidgetContinueWatchingSnapshot`, `WidgetRecommendationSnapshot`). Posters are cached under `filesDir/widget-posters/`. Taps open Universal Links via `MainActivity` + `FilmnetDeepLinkCoordinator`.

**Add widgets:** long-press home screen → Widgets → **ادامه تماشا** or **پیشنهاد فیلم‌نت**.

---

## Player — subtitles, audio, accessibility flags

**Canonical doc:** [docs/player/STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md)

| Topic | Android code |
|-------|----------------|
| Subtitle / audio track menus | `FilmnetPlayerScreen.kt` |
| KMP label resolver + JVM locale fallback | `core/player/.../FilmnetStreamTrackLanguageCodes.kt`, `PlayerTrackLocaleDisplayName.android.kt` |
| Detail flags (`has_deaf_subtitle`, `silent_film`) | `VideoContentDetailTagsAndFlagsSection.kt`, `VideoContentDetailFlagTokens.kt` |
| Flag label catalog | `ContentFlagStaticCatalog.kt` |
| Original title line | `TitleSectionDisplayLogic.kt` |

Localized track labels: `StringKey.Player.AudioTrackDefault`, `SubtitleEnglishDeaf`, `SubtitlePersianDeaf`.

---

## Appendix: design & feed details

### Home feed Coil flags (`WidgetFeed.kt`)

`MAIN_SLIDER_HOME_IMAGES_ENABLED`, `HOME_FEED_WIDGET_IMAGES_ENABLED`, and per-row flags (`POSTER_*`, `CAROUSEL_*`, `CONTINUE_WATCHING_*`, `LIVE_STREAM_*`, etc.).  
`HomeTabScreen` runs prefetch when any flag is `true`.

### Image width hints

`posterServerWidthPx` / `tileCdnWidthPx` / `mediaUrlWithWidthHint` — align with `HomeViewModel.setHomePosterImageSizeHintPx`.
