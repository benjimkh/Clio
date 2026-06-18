---
tags:
  - filmnet
  - general
aliases:
  - "LIVE STREAM CATEGORY HANDOFF"
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: root
source_repo: filmnet-kmp
source_path: docs/features/LIVE_STREAM_CATEGORY_HANDOFF.md
source_sha: 1c63f81b49e348d26b675a1472aa04cd0e5eacc6dcc84fb16eda56f4d73160c4
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Live Stream Category — Feature Handoff

Handoff from **Filmnet Old (`indra`, branch `feature/live`)** to **Filmnet-KMP**.

Use this document when implementing or verifying live category parity in the new app. It describes **what the feature is**, **how it behaves**, **API contracts**, **navigation/auth rules**, **bugs to avoid**, **automated tests**, and **manual QA scenarios**.

**Legacy reference repo:** `/Users/benji/Desktop/Develop/Filmnet Old/indra`  
**Legacy QA CSV (import to Google Sheets):** `indra/qa/live-stream-category-test-scenarios.csv`  
**Copy in KMP repo:** [live-stream-category-test-scenarios.csv](./live-stream-category-test-scenarios.csv)

**Status in KMP (May 2026):** **mobile parity largely done** on `mobile-app` — see §6.1 for remaining gaps. Android TV deferred.

| Area | Status |
|------|--------|
| `GET /live-stream` + `LiveCategoryRegistry` | Done |
| Compact header teaser + mute + scroll/lifecycle pause | Done (mute above scroll layer on Android) |
| Widget feed via shared `WidgetSection` / `WidgetView` (home sizing) | Done |
| Category title + RTL HTML body | Done (`ContentSummaryHtmlPreprocessor`) |
| Conditional-props fetch + badge/grid flags | Done (live category id only) |
| Live carousel tap uses `conditional_flag` playable | Done (`videoContent.isPlayable`) |
| Category toolbar filter hidden on live | **Not ported** (no category filter UI in KMP yet) |
| §4 sign-in / packages from live carousel tap | **Done** (`ContentPlaybackNavigation` + platform bridges) |
| Promoted layout when `< 4` live items | **Not ported** |
| Legacy instrumented/UI test ports | **Partial** (KMP unit tests only) |

---

## 1. Feature summary

The **Live Stream category** is a special category page (e.g. «پخش زنده») backed by **`GET /live-stream`**, not the normal `GET /categories/{id}` flow.

It includes:

1. **Widget feed** — horizontal carousels and tiles (`live_channel`, optional `teaser_video`, etc.)
2. **Compact header mode** (`compact_header: true`) — autoplay **header teaser video** in place of the static cover hero, with gradient overlay, mute control (mobile), and pause when scrolled off-screen
3. **Non-compact mode** — teaser appears as a normal full-width tile in the widget list; tap opens player
4. **Live “now playing” badge** — «در حال پخش» with blinking dot on currently airing live items (requires **conditional-props** follow-up call)
5. **Lifecycle behavior** — pause teaser on app background; resume on return (unless header is collapsed)
6. **Auth-gated playback** — sign-in, subscription access, and playable flag checks before opening player

**Platforms in old app:** Android mobile (primary), Android TV (partial — header teaser + live widgets, no mute).

**KMP target:** Android mobile + iOS first; Android TV later (do **not** port Leanback/XML from old `:tv`).

---

## 2. When to use `/live-stream` vs `/categories/{id}`

| Condition | API |
|-----------|-----|
| Category is the registered **live category** (`special_type` = `live` or `live_stream` on categories list) | `GET /live-stream` |
| Any other category | `GET /categories/{id}` |

**Live category ID registration:** when categories pager loads, find first category where `ContentCategorySpecialType.isLiveCategory()` and store its `id`. Navigation to that id triggers live-stream flow (`LiveCategoryRegistry`).

**Other live-category UX:** filter button is **hidden** on live stream category page (shown on regular categories).

---

## 3. API contracts

Base URL (nightly): `https://api-public.fnightly.com/api-v2/` (env-specific in KMP).

### 3.1 `GET /live-stream`

Returns a **category-shaped payload** with widgets + optional root videos.

```json
{
  "data": {
    "id": "…",
    "title": "پخش زنده",
    "slug": "Live-Stream",
    "special_type": "live",
    "compact_header": true,
    "cover_image_file": { "path": "https://…" },
    "body": "<p>…</p>",
    "widgets": [ … ],
    "videos": [ … ]
  },
  "meta": { "operation_result_code": 0 }
}
```

| Field | Type | Meaning |
|-------|------|---------|
| `compact_header` | `boolean` | `true` → header teaser replaces cover; `teaser_video` widget **removed from feed** |
| `widgets` | array | Includes `teaser_video`, `live_channel`, etc. |
| `videos` | array | Optional flat video grid below widgets |

**Important:** live items in the first response often have `"conditional_flag": "none"`. **Playable / “now playing” state comes from conditional-props** (§3.3).

### 3.2 Widget types

#### `teaser_video`

Autoplay promotional clip. Config item includes nested `file` with `files_info` (HLS or MP4).

| `compact_header` | Behavior |
|------------------|----------|
| `true` | First teaser hoisted to **header player**; widget row **stripped** from feed |
| `false` | **Full-width tile** in feed; tap → open full player (trailer/teaser) |

**Playback URL resolution (order):**

1. `files_info.hls_versions[0].url` (non-blank), else `mp4_versions[0].url` — `getTeaserPlaybackUrl(file)`
2. **Do not** call HLS URL API as first choice (returns 500 for teaser file type in testing)
3. Fallback only: HLS URL endpoint for content/file ids

#### `live_channel`

Schedule/conductor carousel. Each item:

```json
{
  "channel_id": "…",
  "conductor": {
    "title": "…",
    "is_live": true,
    "start_stream_time": "2026-05-22T20:30:00",
    "end_stream_time": "2026-06-20T20:30:00",
    "video_content": {
      "id": "06f97c55-9c34-4967-9800-ad57d22a5d2b",
      "title": "…",
      "conditional_flag": "none",
      "flag": "live_stream",
      "cover_image": { "path": "…" }
    }
  }
}
```

Maps to horizontal **live carousel** rows (16:9 tiles). Each row model carries:

- `isLive = true`
- `liveChannelId = channel_id` (metadata — **do not** use this for carousel tap navigation; see §6)
- `startTime` / `endTime` from conductor

**Promoted layout:** when `live_channel` has **fewer than 4 items**, legacy uses larger promoted cards (`isLiveChannelPromotedLayout`).

### 3.3 `POST /video-contents/conditional-props-compact`

**Body:** JSON array of video content ids.

**Response:** `{ "data": [{ "id": "…", "conditional_flag": "playable" }] }`

**When to call:** only for the registered **live category id** (`FetchCategoryDetailUseCase` + `LiveCategoryRegistry.isLiveCategoryId`). Regular genre categories skip this call.

**Collect ids from:** `collectCategoryConditionalPropsIds()` — all video ids in widget shelves (`live_channel`, carousels, promoted, vitrine, etc.) plus flat `videos` grid on that page.

**Apply flags:** `applyCategoryConditionalFlags()` merges `conditional_flag` onto widget items and grid cells. Item is **now playing** when flag contains `"playable"` (`Content.isPlayable`).

**UI when playable:**

- Badge: **«در حال پخش»** + blinking red dot
- Center play icon visible
- When not playable but `start_stream_time` set → schedule text (`امروز ساعت HH:MM`, `فردا …`, etc.)
- When not playable and no schedule → hide badge

**Schedule formatting:** uses server calendar day vs `start_stream_time`; clock uses 24h `HH:MM` (western digits in legacy).

---

## 4. Navigation & auth (critical — port exactly)

### 4.1 Live carousel item tap (`live_channel` row, `isLive = true`)

This is the **primary** user action on the live category page. Match **Mother Live** behavior:

```
User taps play on live carousel item (isLive = true)
│
├─ NOT signed in ──────────────────► Sign-in screen
│
├─ Signed in, NO has_access ───────► Packages / subscription screen (pass videoId)
│
├─ Signed in, has_access, playable ► Open player with video_content.id
│
└─ Signed in, NOT playable ──────────► Play button hidden; no action on tap
```

**Flags (from conditional-props):**

- `has_access` — flag contains `has_access`
- `playable` — flag contains `playable` (and age restriction rules in legacy)

**Player payload (legacy):** `PlayerFileModel` with `contentId = video_content.id`, `id = same or file id` — same as Mother Live `openPlayerIfPossible`.

### 4.2 Bug fixed in legacy (do NOT repeat in KMP)

**Wrong behavior (pre-fix):** tap checked `liveChannelId` **before** `isLive` and navigated to **TV Channels List** (`TvChannelsListFragment`) using `channel_id`. That ID is **not** a broadcast TV channel id → **«اوپس!»** error page or wrong screen.

**Correct rule:**

```kotlin
// Pseudocode — order matters
if (item.isLive) {
    handleLiveStreamPlayback(item)  // sign-in → packages → player
} else if (item.liveChannelId != null) {
    openTvChannelList(item.liveChannelId)  // rare; non-live items only
}
```

**KMP:** carousel items with `isLive = true` must **never** route to TV channel list solely because `channel_id` is present. Live row tap uses `WidgetNavigationMapper.resolve(..., preferAutoplay = videoContent.isPlayable)` — not `conductor.isLive` and not the raw API `playable` boolean before flags merge.

### 4.3 Category screen must handle auth UI actions

Legacy emitted `NavigateToSignIn` / `NavigateToPackagesList` via shared navigation bus but **CategoryDetailFragment** initially only handled `NavigateToPlayer` — guest taps did nothing.

**KMP requirement:** category detail screen (Compose) must wire:

| Action | Destination |
|--------|-------------|
| Not signed in | Sign-in flow |
| No access | Packages list (with content `videoId`) |
| Playable + access | Player |

### 4.4 Promoted live cards (`WidgetPromotedVideo`, `< 4 items`)

Separate path: navigation type **`LIVE_CHANNEL`** → legacy opens TV channel list by `referenceId`. **Different from carousel tap.** Document for parity; may need product decision in KMP.

### 4.5 Teaser tile tap (`compact_header = false`)

Navigation type **Trailer** → player with embedded URL from `getTeaserPlaybackUrl`. No TV channel redirect.

### 4.6 Filter button

Hidden when `LiveCategoryRegistry.isLiveCategoryId(categoryId)` on legacy category toolbar.

**KMP:** category filter sheet is **not implemented** on `CategoryDetailScreen` yet — nothing to hide; port filter UX first, then gate with `isLiveCategoryId`.

---

## 5. UI behavior checklist (mobile)

| Behavior | Detail |
|----------|--------|
| Header teaser mute | Bottom-right button; toggles volume; content description «قطع و وصل صدا» |
| Pause on scroll | Pause when app bar fully collapsed; resume when expanded |
| Lifecycle | `onPause` → pause teaser; `onResume` → resume if header expanded |
| Leave page | Release player; no audio leak |
| Badge binding | `showLiveNowPlayingBadge(promotedModel)` must **no-op when `promotedModel == null`** so carousel schedule badge still works |
| Play button | Only visible when `conditional_flag` contains `playable` |

---

## 6. KMP implementation map

| Area | Location |
|------|----------|
| Live registry | `core/models/.../category/LiveCategoryRegistry.kt` |
| Teaser URL, widget strip, conditional flags | `core/models/.../live/LiveStreamCategoryUtils.kt` |
| RTL HTML preprocess (shared) | `core/models/.../content/ContentSummaryHtmlPreprocessor.kt` |
| Live carousel normalization | `core/models/.../widget/WidgetLiveExtensions.kt`, `WidgetLiveCarouselItem.kt` |
| `/live-stream` API | `features/categoryDetail/data/config/CategoryDetailApi*.kt` |
| Repository route | `CategoryDetailRepositoryImpl` |
| Fetch orchestration | `FetchCategoryDetailUseCase` (live id only → processor + conditional props) |
| Header/teaser state | `LiveCategoryDetailProcessor`, `CategoryDetailData`, `CategoryDetailState` |
| Register live category id | `features/category/.../CategoryViewModel.kt` |
| Android UI | `apps/androidMobileApp/.../categorydetail/CategoryDetailScreen.kt`, `CategoryHeaderTeaserPlayer.kt` |
| Android widgets | `apps/androidMobileApp/.../tabs/WidgetSection`, `LiveStreamWidget.kt`, `TeaserVideoWidget.kt` |
| iOS UI | `apps/iosApp/.../CategoryDetail/CategoryDetailView.swift`, `CategoryHeaderTeaserView.swift` |
| iOS widgets | `WidgetView.swift`, `LiveStreamWidgetView.swift`, `TeaserVideoWidgetView.swift` |
| Live tap auth routing (KMP) | `core/models/.../navigation/ContentPlaybackNavigation.kt` |
| Android live tap bridge | `ContentPlaybackNavigationBridge.kt`, `LocalFilmnetRouteNavigate`, `LiveStreamWidget.kt` |
| iOS live tap bridge | `ContentPlaybackNavigationBridge.swift`, `LiveStreamWidgetView.swift` |
| Tile sizing (75% × 16:9) | `designSystem/sizing/.../LayoutSize.kt` (`WidgetLayout.liveTileWidthDp`) |
| HTML render (platform) | `VideoContentDetailHtmlStrip.kt`, `String+HTML.swift` (call KMP preprocess) |

**Layout rule:** category widget rows use the same `WidgetSection` / `WidgetView` as home — **no extra horizontal padding** on the category widget column (only per-widget insets inside `WidgetSection`).

### 6.1 Remaining gaps (vs legacy / §4)

| Gap | Notes |
|-----|--------|
| Category filter toolbar | Legacy `FilterModel` on category detail; KMP has no filter chrome yet |
| Live carousel auth routing QA | Implemented via `ContentPlaybackNavigation` — manual verify TC-LS-021–023 |
| `NavigationType.LIVE_CHANNEL` promoted path | Still maps to `API_LISTING` `live-channels/{id}` via `WidgetNavigationResolver` — separate from carousel tap |
| Promoted layout (`< 4` items) | `isLiveChannelPromotedLayout` not ported |
| Schedule badge copy | Uses time substring; full `CoreTimeUtils` parity TBD |
| Android TV | Deferred |

### Legacy indra reference files

| Topic | Path |
|-------|------|
| Live API + conditional props | `app/.../CategoryDetailViewModel.kt` |
| Navigation + auth logic | `app/.../BaseMainViewModel.kt` (VideoDetail branch, `isLive` first) |
| Category UI handlers | `app/.../CategoryDetailFragment.kt` |
| Teaser header player | `app/.../CategoryHeaderTeaserPlayerView.kt` |
| Live carousel row | `app/.../LiveStreamingViewHolder.kt`, `list_row_live_content.xml` |
| Badge utils | `core/.../LiveIndicatorUtils.kt`, `CoreBindingAdapters.kt` |
| Data mapping | `core/.../CoreDataProviderUtils.kt` |
| Mother Live reference flow | `app/.../MotherLiveFragment.kt` → `openPlayerIfPossible` |

---

## 7. Automated tests in legacy (port to KMP)

### 7.1 Unit tests (`core` module — JVM)

Run: `./gradlew :core:testDebugUnitTest`

| Test class | Count | Covers |
|------------|-------|--------|
| `CoreDataProviderUtilsLiveStreamTest` | 18 | Teaser URL/filter, live id collection, conditional flags, promoted layout, registry |
| `CoreTimeUtilsLiveStreamTest` | 5 | Schedule badge text (today/tomorrow/day after) |
| `CoreBindingAdaptersLiveStreamLogicTest` | 3 | `isLiveStreamPlayable()` flag logic |
| `LiveStreamResponseDeserializationTest` | 1 | `compact_header` + `special_type` JSON parse |

**KMP port target:** `commonTest` in `core/models` + `features/categoryDetail` for pure logic (no Android views).

**Already in KMP (`commonTest`):**

| Test | Module |
|------|--------|
| `LiveStreamCategoryUtilsTest` | `core/models` |
| `ContentSummaryHtmlPreprocessorTest` | `core/models` |
| `FetchCategoryDetailUseCaseTest` (live vs non-live gating) | `features/categoryDetail` |
| `CategoryDetailViewModelTest` | `features/categoryDetail` |

### 7.2 UI / instrumented tests (`app` module — device)

Run: `./gradlew :app:installFilmnetNoStoreNightlyIdentifierMasterDebugAndroidTest` then  
`adb shell am instrument -w ir.filmnet.android.nightly.test/androidx.test.runner.AndroidJUnitRunner`

| Test class | Count | Covers |
|------------|-------|--------|
| `LiveStreamBadgeInstrumentedTest` | 4 | Live row badge, play button visibility, data binding |
| `LiveIndicatorInstrumentedTest` | 6 | Badge utils, promoted badge, null-promoted no-op |
| `LiveStreamHeaderTeaserInstrumentedTest` | 3 | Mute toggle, pause/resume without crash |

**KMP port target:** Compose UI tests / shared badge logic tests on Android; XCUITest or unit tests for SwiftUI badge on iOS.

---

## 8. Manual QA test scenarios

**45 scenarios** — full steps in [live-stream-category-test-scenarios.csv](./live-stream-category-test-scenarios.csv).

Import CSV into Google Sheets; optional dropdown script: `indra/qa/google-sheets-pass-fail-dropdown.gs` (Pass/Fail: ✓ / ✗).

### 8.1 Scenario index

| ID | Module | Priority | Platform |
|----|--------|----------|----------|
| TC-LS-001 | Navigation & Entry | P0 | Mobile |
| TC-LS-002 | Navigation & Entry | P0 | TV |
| TC-LS-003 | API & Data Loading | P0 | Both |
| TC-LS-004 | API & Data Loading | P1 | Both |
| TC-LS-005 | Compact Header – Display | P0 | Mobile |
| TC-LS-006 | Compact Header – Display | P0 | TV |
| TC-LS-007 | Compact Header – Fallback | P1 | Mobile |
| TC-LS-008 | Non-Compact Header – Teaser Tile | P0 | Mobile |
| TC-LS-009 | Non-Compact Header – Teaser Tap | P0 | Mobile |
| TC-LS-010 | Non-Compact Header – Teaser Tile | P1 | TV |
| TC-LS-011 | Header Teaser – Mute / Unmute | P0 | Mobile |
| TC-LS-012 | Header Teaser – Pause on Scroll | P0 | Mobile |
| TC-LS-013 | Header Teaser – Lifecycle | P0 | Mobile |
| TC-LS-014 | Header Teaser – Lifecycle + Collapsed | P1 | Mobile |
| TC-LS-015 | Header Teaser – Leave Page | P1 | Mobile |
| TC-LS-016 | Widget List – Teaser Hidden in Compact Mode | P1 | Both |
| TC-LS-017 | Live Channel Widget – Display | P0 | Both |
| TC-LS-018 | Live Badge – Now Playing | P0 | Both |
| TC-LS-019 | Live Badge – Scheduled (Not Yet Live) | P0 | Both |
| TC-LS-020 | Live Badge – No Schedule | P2 | Both |
| TC-LS-021 | Live Content – Tap to Play | P0 | Mobile |
| TC-LS-022 | Live Content – No Access | P0 | Mobile |
| TC-LS-023 | Live Content – Guest User | P1 | Mobile |
| TC-LS-024 | Live Channel – Navigation (promoted) | P1 | Mobile |
| TC-LS-025 | Promoted Live Layout | P2 | Both |
| TC-LS-026 | Promoted Live Layout – Standard Carousel | P2 | Both |
| TC-LS-027 | Conditional Props Loading | P1 | Both |
| TC-LS-028 | Filter Button Hidden | P1 | Mobile |
| TC-LS-029 | Regular Category – No Regression | P1 | Mobile |
| TC-LS-030 | Scroll & Layout | P2 | Mobile |
| TC-LS-031 | Rotation | P2 | Mobile |
| TC-LS-032 | Low Network | P2 | Mobile |
| TC-LS-033 | Teaser URL Priority | P2 | Both |
| TC-LS-034 | Badge – Promoted Carousel Regression | P1 | Both |
| TC-LS-035 | Multiple Widgets Order | P2 | Both |
| TC-LS-036 | Empty Category | P2 | Both |
| TC-LS-037 | Sign In / Sign Out Refresh | P2 | Mobile |
| TC-LS-038 | Deep Link / Re-open | P2 | Mobile |
| TC-LS-039 | TV – Header Teaser Lifecycle | P1 | TV |
| TC-LS-040 | TV – Live Playback | P0 | TV |
| TC-LS-041 | Accessibility – Mute Button | P3 | Mobile |
| TC-LS-042 | Memory / Long Session | P3 | Mobile |
| TC-LS-043 | Mother Live Page Integration | P2 | Mobile |
| TC-LS-044 | Language / RTL Layout | P2 | Both |
| TC-LS-045 | Regression – Video Detail Trailer | P2 | Mobile |

### 8.2 KMP-specific notes on key scenarios

| Scenario | KMP verification focus |
|----------|------------------------|
| TC-LS-021 | Opens **player** with video id — **not** TV channel list |
| TC-LS-022 | Navigates to **packages** with videoId |
| TC-LS-023 | Navigates to **sign-in** from category screen |
| TC-LS-034 | Badge visible on carousel rows when `promotedModel` is null in badge layout |
| TC-LS-018–020 | Re-fetch conditional-props after auth state change (TC-LS-037) |

### 8.3 QA environment

| Item | Value |
|------|-------|
| Nightly package (legacy) | `ir.filmnet.android.nightly` |
| API (nightly) | `https://api-public.fnightly.com` |
| Test accounts | Guest, entitled (has_access + playable), non-entitled signed-in |
| CMS | One category `compact_header: true`, one `false`; both with `teaser_video` + `live_channel` |

---

## 9. Related KMP docs

- [CATEGORY_DETAIL_PAGINATION.md](../guides/pagination/CATEGORY_DETAIL_PAGINATION.md)
- [architecture/VIEWMODEL_ARCHITECTURE.md](../architecture/VIEWMODEL_ARCHITECTURE.md)
- [development/ANDROID_MOBILE_GUIDE.md](../development/ANDROID_MOBILE_GUIDE.md)

---

## 10. Changelog

| Date | Change |
|------|--------|
| May 2026 | Initial handoff from indra `feature/live` |
| May 2026 | KMP partial parity noted |
| May 2026 | Added §4 navigation/auth, legacy bug fixes, automated tests, full QA scenario index (45 cases), CSV copy in repo |
| May 2026 | §6 map synced to codebase; §6.1 gaps; conditional-props scoped to live category; KMP unit test table; layout/HTML notes |
| May 2026 | §4 live carousel tap: `ContentPlaybackNavigation` (sign-in / packages / player) on Android + iOS |

---

*When re-opening this in a KMP agent chat, attach this file and say: “Implement/verify live stream category per LIVE_STREAM_CATEGORY_HANDOFF.md”.*
