---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "QA UI TEST SCENARIOS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/QA_UI_TEST_SCENARIOS.md
source_sha: 6ce94eb539e350017d84d042469c5ee49751bed30fe57841ce2732e0a1287725
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet Mobile — QA UI Test Scenarios (Android + iOS)

**Audience:** QA, release managers, automation engineers  
**Apps:** `apps/androidMobileApp` (Compose), `apps/iosApp` (SwiftUI)  
**Shared logic:** `core/*`, `features/*` (ViewModels, `AppDeepLinkParser`, auth, commerce)  
**Last updated:** 2026-05-23  
**Master test plan (implementation tracking):** [docs/testing/TEST_PLAN.md](testing/TEST_PLAN.md)

Both platforms share the **same KMP deep-link parser** (`AppDeepLinkParser.kt`) and business rules, but **navigation shells differ**. Scenarios below call out platform-specific behavior where it matters.

---

## How to use this document

| Column / tag | Meaning |
|--------------|---------|
| **Both** | Must pass on Android and iOS |
| **Android** | Android-only UI or intent behavior |
| **iOS** | iOS-only UI or universal-link behavior |
| **P0 / P1 / P2** | Smoke / feature / extended |

Each scenario includes **preconditions**, **steps**, **expected results**, **edge cases**, and **platform notes** when behavior diverges.

**Automation:** Android has in-repo instrumented tests; iOS has XCUITest sources + one-time Xcode target setup (see [Automation](#automation-android--ios)).

---

## Test environments & builds

| Platform | Daily QA | Pre-release | Notes |
|----------|----------|-------------|--------|
| **Android** | `stagingDebug` APK | `productionRelease` APK | Flavors: `staging` → nightly API, `production` → prod API (`build.gradle.kts`) |
| **iOS** | Debug / TestFlight staging | App Store build | After KMP changes: `./apps/iosApp/build-framework.sh` |

**Prerequisites (both):**

- Network to Filmnet API (unless testing offline/download paths).
- Test MSISDNs: guest, single-profile, multi-profile, kid profile, max-sessions account, active subscription, lapsed subscription, wallet balance.
- **Billing:** Google Play test account (Android); Sandbox Apple ID (iOS StoreKit).
- Run critical paths in **FA (RTL)** and **EN (LTR)**.

---

## Navigation reference (QA)

### Android (`FilmnetMainTabShell`)

- **3 tabs:** Home, Search, Categories — single activity, floating tab bar (`FilmnetTestTags.TAB_*`).
- **Detail routes** pushed on the **active tab’s** `NavHost` (`FilmnetRoute.kt`): video, category, packages, downloads, continue watching, person, API listing, web/external, cinema ticket.
- **Profile:** full-screen **overlay** `ProfileNavOverlay` (separate `NavHost`, `profile_*` routes).
- **Auth:** full-screen **overlay** `AuthEntryOverlay` (not a tab).
- **Deep links:** `MainActivity` → `FilmnetDeepLinkCoordinator` → consumed in `FilmnetSessionDeepLinkEffects` (home tab focus + route / profile hub).

### iOS (`MainTabView`)

- **3 tabs:** `HomeView`, `SearchView`, `CategoriesView` — each has its **own** `NavigationStack` / `NavigationPath`.
- **Detail routes:** `NavigationDestination` enum on the stack of the tab that opened them; deep links **always switch to tab 0 (Home)** then push on **Home’s** path (`HomeView` + `DeepLinkCoordinator`).
- **Profile:** pushed on stack as `.profile` (`ProfileView`) — not a separate overlay graph.
- **Auth:** Home presents **`EnterNumberView` sheet**; profile hub can also push auth sub-routes via `AuthNavigation`.

### Important cross-platform differences

| Topic | Android | iOS |
|--------|---------|-----|
| Profile entry | Overlay on top of tabs | `NavigationStack` push on Home (or tab where opened) |
| Auth entry (guest) | Full-screen overlay | Sheet from Home toolbar |
| Deep link `/profile` | Opens profile overlay if `ProfileSelected` | Pushes profile on **Home stack** only if `ProfileSelected`; still clears pending route if guest |
| Deep link before shell ready | Queued in `FilmnetDeepLinkCoordinator.deferredUrl` | Queued in `DeepLinkCoordinator.deferredURL` |
| Kid profile switch | Home reload + optional kids category route | Home tab selected, stack reset, optional kids category push |
| Packages checkout return | `android://filmnet.ir/packages/{ref}` | `ios://` / `app://` schemes in `Info.plist` |
| Player | Compose / Media3 screen | `fullScreenCover` + `VideoPlayer` |

---

## P0 — Smoke (every build)

### SMOKE-01 — Cold launch [Both]

**Preconditions:** App not running; network available.

**Steps:**

1. Force-quit app.
2. Launch from launcher.
3. Wait through splash.

**Expected:**

- No crash.
- Splash dismisses after auth state known + splash animation (`FilmnetMobileShellWithSplash` / `ContentView`).
- Home tab visible with feed skeleton or content.

**Edge cases:**

- First install (no cached session) → guest home with login/register.
- Returning user with valid token → may briefly show loading on home toolbar before avatar.
- **Slow network:** skeleton visible up to ~30s; must not infinite spinner as *only* home state (shimmer/skeleton allowed per design guidelines).

**Platform notes:** iOS sets `deepLinkCoordinator.isShellReady` after splash gate in `ContentView`.

---

### SMOKE-02 — Tab switching [Both]

**Preconditions:** Shell visible.

**Steps:**

1. Tap Home → Search → Categories → Home.
2. Observe tab highlight and screen content.

**Expected:**

- Each tab shows correct root screen.
- Returning to Home preserves or reloads feed per product rules (no crash).

**Edge cases:**

- Rapid double-tap tabs → no crash, ends on last selected tab.
- Switch tab while home pagination loading → no stuck loading on other tabs.

**Platform notes:** Android uses `FilmnetTestTags.TAB_*`; iOS uses system tab bar (index 0/1/2).

---

### SMOKE-03 — Home feed load [Both]

**Preconditions:** Network on.

**Steps:**

1. On Home, wait for first paint.
2. Scroll through several widget rows.

**Expected:**

- Initial state: layout-matched **skeleton**, not full-screen spinner only.
- Widgets appear (slider, carousels, etc. per API).
- Pagination / load-more if present loads additional rows or shows error row with retry.

**Edge cases:**

- Empty API response → empty state, not crash.
- Partial widget failure → other rows still visible if API returns mixed payload.
- **Kid profile:** feed may differ; home may auto-navigate to kids category (see HOME-07).

---

### SMOKE-04 — Guest auth entry [Both]

**Preconditions:** Logged out (no `ProfileSelected`).

**Steps:**

1. On Home, locate login/register control.
2. Tap it.

**Expected:**

- **Android:** `AuthEntryOverlay` full screen (`FilmnetTestTags.AUTH_ENTRY_OVERLAY`).
- **iOS:** `EnterNumberView` sheet (`FilmnetAccessibilityID.authEntryOverlay`).
- Phone entry step visible.

**Edge cases:**

- Tap while `AuthState.Loading` on toolbar → no action / spinner only (Android HomeTopBar; iOS toolbar guard).
- Dismiss auth (back) → returns to home as guest.

---

### SMOKE-05 — Deep link home [Both]

**Preconditions:** App installed.

**Steps:**

1. With app in background, open home URL (commands below).
2. Repeat from cold start (link opens app).

**Expected:**

- App foregrounds; **Home tab** selected.
- Home stack at root (iOS clears `NavigationPath` on `openHome`).

**Commands:**

```bash
# Android
adb shell am start -a android.intent.action.VIEW -d "https://filmnet.ir/home"

# iOS Simulator
xcrun simctl openurl booted "https://filmnet.ir/home"
```

**Edge cases:**

- Link received **before** shell ready → applied after splash (deferred queue).
- `https://filmnet.ir/` (root) → same as home (`OpenApp`).

---

### SMOKE-06 — Force update gate [Both]

**Preconditions:** Staging/build where `/client/startup-info` returns `client_update_info` with `isBlocking=true`, or mock in debug.

**Steps:**

1. Cold start.

**Expected:**

- Blocking overlay; user cannot use app until update (or QA bypass build without force flag).

**Edge cases:**

- Optional update → dismissible; app usable after dismiss.
- Force update dismissed incorrectly → must not happen on blocking mode.

**Automation note:** Blocks instrumented/XCUITest shell waits — use non-blocking staging for CI.

---

## P1 — Authentication & profiles

### AUTH-01 — Valid phone → OTP [Both]

**Preconditions:** Guest; valid test MSISDN.

**Steps:** Enter MSISDN → submit.

**Expected:** OTP screen; SMS/API OTP path per environment.

**Edge cases:** Invalid format MSISDN → inline validation, no navigation. Rate limit → error message.

---

### AUTH-02 — Valid OTP [Both]

**Preconditions:** OTP screen for test number.

**Steps:** Enter correct OTP.

**Expected:** Password entry, profile selection, or direct profile list depending on account type.

**Edge cases:** Expired OTP; resend OTP; switch language on OTP screen (FA/EN).

---

### AUTH-03 — Invalid OTP [Both]

**Steps:** Enter wrong OTP repeatedly.

**Expected:** Error text; field remains editable; no crash.

**Edge cases:** Lockout / throttle message from API if configured.

---

### AUTH-04 — Password login (existing user) [Both]

**Preconditions:** Account with password auth enabled.

**Steps:** Phone → password path → correct password.

**Expected:** Profile picker or auto-selected profile → home with avatar.

**Edge cases:** Wrong password; forgot password entry from same flow.

---

### AUTH-05 — Set password (new user) [Both]

**Preconditions:** Account requiring password setup after OTP.

**Steps:** Complete set-password UI with valid rules.

**Expected:** Success; continue to profiles; password policy hints match `StringKey` rules.

**Edge cases:** Weak password rejected; mismatch confirm password.

---

### AUTH-06 — Multi-profile selection [Both]

**Preconditions:** Account with 2+ profiles.

**Steps:** Select each profile in turn from picker.

**Expected:** Home reloads; avatar/name updates; kid vs adult content rules apply.

**Edge cases:**

- Select kid profile → **Android:** may set `pendingHomeRoute` to kids category. **iOS:** `filmnetHomeShouldReloadForProfileChange` resets stack and may push kids category.
- PIN-protected profile if enabled → PIN sheet before entry.

---

### AUTH-07 — Session management (device limit) [Both]

**Preconditions:** Account at max active sessions.

**Steps:** Login until session management screen appears.

**Expected:** List of sessions; revoke one → login continues.

**Edge cases:** Revoke current device; revoke all others.

---

### AUTH-08 — Logout [Both]

**Preconditions:** Logged in with profile selected.

**Steps:** Profile hub → sign out → confirm.

**Expected:**

- **Android:** overlay closes; guest login on home.
- **iOS:** pop to home; guest login button; `NavigationPath` must not leave user on profile without session.

**Edge cases:** Logout while video playing → player closes. Logout with pending deep link → link cleared or re-evaluated as guest.

---

### AUTH-09 — Forgot password from profile [Both]

**Preconditions:** Logged in.

**Steps:** Profile → change password → forgot → OTP → new password.

**Expected:** Success; can log in with new password on next auth.

**Platform notes:** iOS uses `AuthNavigation` from `ProfileView` + notification `.filmnetAuthRecoverPasswordFromProfile`.

---

### AUTH-10 — Auth back stack [Both]

**Steps:** Phone → OTP → press back at each step.

**Expected:** Navigates back one step; from root dismisses overlay/sheet.

**Edge cases:** Android system back; iOS swipe dismiss on sheet (should not leave orphan auth state).

---

### AUTH-11 — Auth during deep link [Both]

**Preconditions:** Guest.

**Steps:** Open `https://filmnet.ir/contents/{UUID}` then complete login.

**Expected:** After profile selected, content detail reachable (may need second navigation depending on pending route consumption).

**Edge cases:** Login abandoned mid-flow → guest home, content not opened.

---

## P1 — Home & widgets

### HOME-01 — Main slider [Both]

**Steps:** Swipe hero; tap slide.

**Expected:** Navigation per `WidgetNavigationMapper` (content, category, listing, packages, external).

**Edge cases:** Single slide; broken image URL → placeholder, no crash.

---

### HOME-02 — Carousel / poster row [Both]

**Steps:** Tap poster in carousel widget.

**Expected:** Correct detail or listing; back returns to home.

**Edge cases:** Continue watching row vs standard carousel different tap targets.

---

### HOME-03 — Continue watching strip [Both]

**Preconditions:** Account with continue-watching items.

**Steps:** Tap item on home strip.

**Expected:** Video detail; resume offset applied when playing.

**Edge cases:** Mark as seen from overlay on strip (iOS/Android parity with list screen).

---

### HOME-04 — Continue watching full list [Both]

**Steps:** Profile → continue watching **or** home widget “see all” if present **or** route `continue_watching` (Android).

**Expected:** Grid/list matches API; tap → detail.

**Edge cases:** Empty list copy; remove from list action.

---

### HOME-05 — Live stream widget [Both]

**Steps:** Tap live channel tile.

**Expected:** API listing or player per mapper — **not** external browser for in-app tags.

---

### HOME-06 — Subscription callout pill [Both]

**Preconditions:** User near subscription end or without subscription per `HomeSubscriptionCalloutRules`.

**Steps:** Observe pill on home; tap if tappable.

**Expected:** Correct copy (FA/EN); navigates to packages when configured.

---

### HOME-07 — Kid profile routing [Both]

**Preconditions:** Kid profile.

**Steps:** Switch to kid profile from hub.

**Expected:** Home focused; kids/teen category surfaced (platform-specific navigation above).

---

### HOME-08 — Home error & retry [Both]

**Preconditions:** Airplane mode or API error.

**Steps:** Open home.

**Expected:** Error UI with retry; optional “watch offline” → downloads.

**Edge cases:** Retry after network restored → feed loads.

---

### HOME-09 — Home pagination error [Both]

**Steps:** Load home; scroll to trigger load-more; simulate failure on page 2.

**Expected:** Inline error + retry on page 2; page 1 still scrollable.

---

## P1 — Search

### SRCH-01 — Query debounce [Both]

**Steps:** Type quickly “films”.

**Expected:** Results update after debounce (~300ms iOS; VM-driven Android); no request per keystroke flood in logs.

**Edge cases:** 1-character query → empty/placeholder per product rules; clear field resets.

---

### SRCH-02 — Clear search [Both]

**Steps:** Type text → tap clear.

**Expected:** Field empty; results reset.

---

### SRCH-03 — Filter sheet [Both]

**Steps:** Open filters → change type/genre/sort → apply.

**Expected:** Sheet closes; results filtered; filter icon shows active state.

**Edge cases:** Clear all filters; dismiss without apply → no change.

---

### SRCH-04 — Search result navigation [Both]

**Steps:** Tap movie/series result.

**Expected:** `VideoContentDetail` with correct id.

**Edge cases:** Person vs content result types if shown.

---

### SRCH-05 — Search offline / error [Both]

**Steps:** Disable network on error state.

**Expected:** Error copy + retry; offline CTA to downloads if implemented.

---

### SRCH-06 — Search stack isolation [iOS]

**Steps:** Search tab → push detail → switch to Home tab → back to Search.

**Expected:** Search stack still on detail **or** root per product — document actual behavior; must not crash.

**Platform notes:** Android Search tab has separate `NavHost` — same isolation expectation.

---

## P1 — Categories

### CAT-01 — Grid load [Both]

**Steps:** Open Categories tab.

**Expected:** Skeleton → 2-column grid.

---

### CAT-02 — Type segments [Both]

**Preconditions:** Multiple `CategoryType`s from API.

**Steps:** Switch Movies / Series / etc.

**Expected:** Grid filters without leaving tab.

---

### CAT-03 — Category detail [Both]

**Steps:** Tap category.

**Expected:** Listing screen; tap title → video detail.

---

### CAT-04 — Pull to refresh [Both]

**Steps:** Pull down on grid.

**Expected:** Refresh indicator; data reloads.

---

### CAT-05 — Empty & error [Both]

**Edge cases:** API empty → empty state. API error → retry works.

---

## P1 — Video content detail & watch

### VOD-01 — Detail layout [Both]

**Steps:** Open any title from home/search.

**Expected:** Hero, title, metadata, watch row, related sections load.

---

### VOD-02 — Watch (subscribed / entitled) [Both]

**Preconditions:** Active entitlement.

**Steps:** Tap Watch.

**Expected:** Player opens; playback starts.

**Edge cases:** Resume dialog if progress > 5s (iOS `showResumePlaybackChoice`).

---

### VOD-03 — Watch (not entitled) [Both]

**Steps:** Tap rent/buy/subscribe CTA.

**Expected:** Packages or checkout flow.

**Platform notes:** Android may use Custom Tabs / Play Billing; iOS StoreKit in cinema/packages flows.

---

### VOD-04 — Bookmark toggle [Both]

**Steps:** Toggle bookmark on detail.

**Expected:** State updates; appears in profile bookmarks.

**Edge cases:** Toggle offline → queue/error. Remove from bookmarks screen → detail reflects on return.

---

### VOD-05 — Episodes (series) [Both]

**Preconditions:** Serial content.

**Steps:** Open season/episode list; select episode.

**Expected:** Correct episode detail/play.

---

### VOD-06 — Purchase return on content [Both]

**Preconditions:** Test `purchaseReferenceId`.

**Steps:** Open `android://filmnet.ir/contents/{uuid}/{ref}` or `ios://filmnet.ir/contents/{uuid}/{ref}`.

**Expected:** Detail opens; reference validated; watch unlocked after success.

**Edge cases:** Invalid ref → error, no false entitlement.

---

### VOD-07 — Cinema online ticket [Both]

**Steps:** Open cinema deep link or in-app ticket CTA.

**Expected:** `CinemaOnlineTicketView` / Android cinema route; purchase flow; return refreshes detail (iOS notification `.filmnetCinemaTicketFlowEnded`).

---

### VOD-08 — Watch gated login [Both]

**Preconditions:** Guest.

**Steps:** Tap watch on entitled-looking promo (if shown).

**Expected:** Auth presented; after login, can complete watch.

---

### VOD-09 — Next episode autoplay [iOS]

**Steps:** Finish episode with autoplay next configured.

**Expected:** Player closes; pushes next content on stack with autoplay.

**Platform notes:** Verify Android parity if implemented in player bridge.

---

## P1 — Packages & billing

### PKG-01 — Packages screen entry [Both]

**Entry points:** Profile renewal, widget, deep link, watch CTA.

**Expected:** Plans grouped (`PackagesScreen` / `PackagesView`); localized prices.

---

### PKG-02 — Discount code [Both]

**Steps:** Deep link `https://filmnet.ir/packages?code=TEST` or enter code in UI.

**Expected:** Discount reflected before purchase.

**Edge cases:** Invalid code message; expired code.

---

### PKG-03 — Google Play billing [Android]

**Preconditions:** Play Store available; license tester account.

**Steps:** Complete subscription purchase.

**Expected:** Play sheet → success → entitlement active.

---

### PKG-04 — Web / IPG fallback [Android]

**Preconditions:** Device without Play Store or `onInAppBillingUnavailable`.

**Expected:** Custom Tabs / web checkout; return URL `android://` handled.

---

### PKG-05 — StoreKit purchase [iOS]

**Preconditions:** Sandbox Apple ID.

**Steps:** Purchase subscription in `PackagesView`.

**Expected:** StoreKit sheet → success → profile shows subscription.

---

### PKG-06 — Purchase return packages [Both]

**Steps:** Open `…/packages/{purchaseReferenceId}` via app scheme.

**Expected:** Packages screen; reference consumed; subscription activates.

```bash
adb shell am start -a android.intent.action.VIEW -d "android://filmnet.ir/packages/TEST_REF"
xcrun simctl openurl booted "ios://filmnet.ir/packages/TEST_REF"
```

---

## P1 — Profile hub

### PROF-01 — Open hub [Both]

**Preconditions:** `ProfileSelected`.

**Steps:** Tap home avatar.

**Expected:**

- **Android:** `ProfileNavOverlay` (`PROFILE_OVERLAY` tag).
- **iOS:** `ProfileView` pushed (`profileOverlay` id).

---

### PROF-02 — Bookmarks [Both]

**Steps:** Open bookmarks; remove one item.

**Expected:** List updates; detail bookmark state synced.

---

### PROF-03 — Watch history [Both]

**Steps:** Open history → tap item.

**Expected:** Navigates to content.

---

### PROF-04 — Active subscriptions [Both]

**Steps:** View list; cancel/unsubscribe if allowed.

**Expected:** Confirmation; API updates; UI reflects cancellation rules.

---

### PROF-05 — Purchase history [Both]

**Expected:** Read-only transactions list.

---

### PROF-06 — Wallet transactions [Both]

**Expected:** List loads; empty state if none.

---

### PROF-07 — Purchased videos [Both]

**Expected:** API listing `users/_self/purchases`; tap → detail.

---

### PROF-08 — Support [Both]

**Expected:** Support/help content loads.

---

### PROF-09 — Profile switch [Both]

**Steps:** Switch profile from hub.

**Expected:** Home reload; kid routing if applicable; **Android** overlay may close; **iOS** stack reset on notification.

---

### PROF-10 — Profile deep link guest [Both]

**Preconditions:** Guest.

**Steps:** Open `https://filmnet.ir/profile`.

**Expected:** Home tab; **no** profile UI; pending route cleared.

---

### PROF-11 — Profile deep link logged in [Both]

**Preconditions:** Profile selected.

**Expected:** Profile hub visible.

---

## P1 — Downloads

### DL-01 — Offline list deep link [Both]

```bash
adb shell am start -a android.intent.action.VIEW -d "filmnet://offlinevideolist"
xcrun simctl openurl booted "filmnet://offlinevideolist"
```

**Expected:** Downloads screen on **home stack** (Android navigates via home `NavHost`; iOS appends on Home path).

---

### DL-02 — Active download progress [Both]

**Steps:** Start download; observe progress.

**Expected:** Progress updates; pause/resume if supported.

---

### DL-03 — Play downloaded [Both]

**Steps:** Open completed item.

**Expected:** Offline playback without network.

---

## P1 — Deep links (full matrix)

Parser reference: `core/models/.../AppDeepLinkParser.kt`  
Android coordinator: `FilmnetDeepLinkCoordinator.kt`  
iOS coordinator: `DeepLinkCoordinator.swift`

| ID | URL (examples) | Logged in | Expected |
|----|----------------|-----------|----------|
| DLNK-01 | `https://filmnet.ir/home`, `/`, `android://filmnet.ir/home` | Any | Home tab; home stack root |
| DLNK-02 | `https://filmnet.ir/profile` | Profile selected | Profile hub |
| DLNK-03 | `https://filmnet.ir/profile` | Guest | Home only; no profile UI |
| DLNK-04 | `https://filmnet.ir/packages?code=COUPON` | Any | Packages + coupon |
| DLNK-05 | `https://filmnet.ir/packages/{ref}` | Any | Packages + purchase return |
| DLNK-06 | `https://filmnet.ir/contents/{valid-uuid}` | Any | Video detail |
| DLNK-07 | `https://filmnet.ir/contents/{valid-uuid}/slug` | Any | Slug ignored; same as DLNK-06 |
| DLNK-08 | `android://filmnet.ir/contents/{uuid}/{ref}` | Any | Detail + purchase validation |
| DLNK-09 | `ios://filmnet.ir/contents/{uuid}/{ref}` | Any | Same as DLNK-08 on iOS |
| DLNK-10 | `https://filmnet.ir/cinemaOnline/{uuid}/{ref}` | Any | Cinema ticket flow |
| DLNK-11 | `filmnet://offlinevideolist` | Any | Downloads |
| DLNK-12 | `https://filmnet.ir/contents/not-a-uuid` | Any | Treated as `OpenApp` / home (no crash) |
| DLNK-13 | Empty / malformed URL | Any | No crash; default home |
| DLNK-14 | Link before splash ends | Any | Deferred then applied once |

**Edge cases:**

- App in picture-in-picture / player fullscreen → link brings app forward and navigates.
- Duplicate link while already on target screen → no duplicate stacks or crash.
- **iOS:** Search/Categories stacks unchanged when home deep link fires.
- **Android:** `OpenProfileHub` only when `AuthState.ProfileSelected`.

---

## P2 — Player

### PLAY-01 — Start playback [Both]

**Expected:** Video plays; audio; controls visible.

### PLAY-02 — Pause / resume [Both]

### PLAY-03 — Seek [Both]

### PLAY-04 — Exit player [Both]

**Expected:** Returns to detail; orientation restored (Android `FilmnetPlayerOrientation`).

### PLAY-05 — Locked / unentitled [Both]

**Expected:** Unlock / purchase prompt, not silent failure.

### PLAY-06 — Background audio [Both]

**Edge case:** Background app during playback → behavior per platform policy.

---

## P2 — Localization & accessibility

### L10N-01 — Language toggle [Both]

**Steps:** Switch EN ↔ FA in app settings or system.

**Expected:** All `StringKey` strings update; no clipped overflow on tabs/buttons.

### L10N-02 — RTL layout [Both]

**Preconditions:** FA.

**Expected:** Tab bar, carousels, back affordances mirror correctly.

### A11Y-01 — Screen reader [Both]

**Steps:** TalkBack (Android) / VoiceOver (iOS) on home, detail, player.

**Expected:** Meaningful labels; focus order logical.

**Known gaps:** Some icons `contentDescription = null` on Android; iOS login button visible text may differ from accessibility label — file defects if blocking.

### A11Y-02 — Player controls [Android]

**Expected:** Fixed English labels on player (“Play”, “Pause”, …) for automation.

---

## P2 — Resilience & system

### RES-01 — Background / foreground [Both]

**Steps:** Background 5+ minutes → return.

**Expected:** Restore or reload without corrupt nav.

### RES-02 — Process death [Android]

**Steps:** Enable “Don’t keep activities”; navigate deep; rotate.

**Expected:** Restored to sensible root or recreated stack.

### RES-03 — Low network [Both]

**Steps:** Network Link Conditioner / emulator throttle.

**Expected:** Skeletons, errors, retries — no ANR.

### RES-04 — Optional app update [Both]

**Expected:** Dismiss → app usable.

### RES-05 — Duplicate login [Both]

**Steps:** Open auth twice (rapid tap login).

**Expected:** Single overlay/sheet.

---

## Automation (Android + iOS)

### Shared test identifiers

| ID | Android (`FilmnetTestTags`) | iOS (`FilmnetAccessibilityID`) |
|----|----------------------------|--------------------------------|
| Main tab bar | `main_tab_bar` | `main_tab_bar` |
| Tab home / search / categories | `tab_home`, etc. | same |
| Home feed | `home_feed_list` | same |
| Login / profile | `home_login_register`, `home_profile_avatar` | same |
| Search field / filter | `search_query_field`, `search_filter_button` | same |
| Auth / profile | `auth_entry_overlay`, `profile_overlay` | same |

### Android — Compose UI Test (instrumented)

**Path:** `apps/androidMobileApp/src/androidInstrumentedTest/`

```bash
./gradlew :apps:androidMobileApp:connectedStagingDebugAndroidTest
```

| Class | Coverage |
|-------|----------|
| `MainActivityLaunchTest` | Application wiring |
| `FilmnetTabNavigationInstrumentedTest` | Tab navigation |
| `FilmnetGuestAuthInstrumentedTest` | Guest login → auth overlay |
| `FilmnetSearchInstrumentedTest` | Search input + filter |
| `FilmnetDeepLinkInstrumentedTest` | Home deep link via coordinator |

**CI notes:** Clear app data for guest tests; avoid blocking force-update on staging.

### iOS — XCUITest

**Sources:** `apps/iosApp/iosAppUITests/`  
**Target:** `iosAppUITests` (in `iosApp.xcodeproj`)  
**Full guide:** [docs/ios/UI_TESTS_SETUP.md](../ios/UI_TESTS_SETUP.md)

```bash
./scripts/run-ios-ui-tests.sh
```

| Class | Coverage |
|-------|----------|
| `FilmnetLaunchUITests` | Tab bar; feed or guest/login/profile |
| `FilmnetTabNavigationUITests` | Tab bar indices 0/1/2 + screen ids |
| `FilmnetGuestAuthUITests` | Guest login → auth sheet |
| `FilmnetSearchUITests` | Search field + filter; type query |
| `FilmnetDeepLinkUITests` | `https://filmnet.ir/home` via `FILMNET_UI_TEST_DEEP_LINK` |

**CI notes:** Reset simulator for guest tests; `./apps/iosApp/build-framework.sh` after KMP changes; use a simulator name that exists on the runner (e.g. `iPhone 17`).

### Automation coverage (both platforms)

| Class | Android | iOS | Covers |
|-------|---------|-----|--------|
| Launch / shell | `MainActivityLaunchTest` | `FilmnetLaunchUITests` | SMOKE-01 |
| Tab navigation | `FilmnetTabNavigationInstrumentedTest` | `FilmnetTabNavigationUITests` | SMOKE-02 |
| Guest auth entry | `FilmnetGuestAuthInstrumentedTest` | `FilmnetGuestAuthUITests` | SMOKE-04 |
| Search + filter | `FilmnetSearchInstrumentedTest` | `FilmnetSearchUITests` | SRCH-01..03 |
| Deep links | `FilmnetDeepLinkInstrumentedTest` | `FilmnetDeepLinkUITests` | DLNK-01 |
| Splash | `FilmnetSplashInstrumentedTest` 🔲 | `FilmnetSplashUITests` 🔲 | SMOKE-01 extended |
| Force update | `FilmnetForceUpdateInstrumentedTest` 🔲 | `FilmnetForceUpdateUITests` 🔲 | SMOKE-06 |
| Tablet layout | `FilmnetTabletLayoutInstrumentedTest` 🔲 | `FilmnetTabletLayoutUITests` 🔲 | TABLET-01..02 |
| Home + all widgets | 13 files 🔲 | 13 files 🔲 | HOME-01..09, PEEK-01..04 |
| Auth (complete) | 7 files 🔲 | 6 files 🔲 | AUTH-01..11 |
| Profile (complete) | 11 files 🔲 | 9 files 🔲 | PROF-01..11 |
| VideoContentDetail | 8 files 🔲 | 6 files 🔲 | VOD-01..09 |
| Player | 6 files 🔲 | 4 files 🔲 | PLAY-01..06, PLAY-08, PLAY-13 (track labels — [STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md)) |
| Remaining screens | 5 files 🔲 | 6 files 🔲 | CAT, DL, PKG, ARTIST |
| Monkey / stress | 8 files 🔲 | 2 files 🔲 | MONKEY-01..10 |

🔲 = pending implementation — see [TEST_PLAN.md](testing/TEST_PLAN.md)

---

## Suggested test cycles

| Cycle | Scope | Est. time |
|-------|--------|-----------|
| **Nightly** | P0 + P1 tabs, auth smoke, home, search, 3 deep links | 2–3 h × 2 platforms |
| **RC** | All P1 + deep link matrix + billing sandbox | 1–1.5 days |
| **Store** | P0 on production + one purchase path per platform | 2–3 h |

---

---

## P1 — Tablet layout

### TABLET-01 — Navigation rail [Android + iPad]

**Preconditions:** App running on tablet/large-screen device (sw600dp+). Android: `FilmnetTabletNavigationRail`. iOS: `FilmnetTabletMainShell`.

**Steps:**
1. Launch on tablet.
2. Observe navigation rail (left side).
3. Tap each rail item.
4. Tap current rail item again (re-tap).

**Expected:**
- Bottom tab bar is **hidden**; rail is visible on left.
- Each rail item navigates to correct root screen.
- Re-tap scrolls active screen to top.
- Rail highlights active tab correctly.

**Edge cases:**
- Rotate between landscape/portrait (if allowed on tablet) → rail stays visible.
- Deep link fires → correct rail item highlighted.
- Profile avatar accessible from rail or toolbar (platform-specific).

---

### TABLET-02 — Landscape-first orientation [Android]

**Preconditions:** Android tablet, cold start.

**Steps:**
1. Cold-start app on tablet.
2. Observe orientation.
3. Attempt manual portrait rotation.

**Expected:**
- App launches in landscape.
- Portrait rotation is **blocked** (tablet shell enforces landscape-first per `FilmnetTabletNavigationRail`).
- Player fullscreen: existing orientation lock still applies.

**Edge cases:**
- Fold/unfold on foldable → layout adapts; no crash.
- External display attached → no crash.

---

## P1 — Widget teaser peek

### PEEK-01 — Long-press triggers peek [Both]

**Preconditions:** Home feed visible with at least one widget item.

**Steps:**
1. Long-press a content poster/card in any home widget.
2. Hold until peek overlay appears.

**Expected:**
- Peek overlay appears over the item after threshold (~400 ms).
- Tab bar hides during peek (Android: `WidgetTeaserPeekCoordinator`; iOS: `WidgetTeaserPeekOverlay`).
- Short press (< threshold) → no peek.

**Edge cases:**
- Long-press on widget header (not a card) → no peek.
- Long-press while home is still loading → no peek, no crash.
- Rapid long-press on different items sequentially → last item's peek shown, no overlap.

---

### PEEK-02 — Drag down dismisses peek [Both]

**Preconditions:** Peek overlay visible.

**Steps:**
1. After peek opens, drag finger downward past dismiss threshold.
2. Lift finger.

**Expected:**
- Peek overlay dismisses without navigating.
- Tab bar reappears.
- Home feed is still scrollable.

**Edge cases:**
- Drag to threshold boundary and back → no dismiss if returned above threshold.
- Very slow drag → no accidental dismiss.

---

### PEEK-03 — Release navigates to detail [Both]

**Preconditions:** Peek overlay visible.

**Steps:**
1. After peek opens, release finger without dragging past dismiss threshold.

**Expected:**
- Navigates to `VideoContentDetail` for the peeked item.
- Peek overlay closes.

**Edge cases:**
- Item with no content ID → no navigation, no crash.
- Network off at release → detail opens with error panel.

---

### PEEK-04 — Lift without drag cancels [Both]

**Preconditions:** Home feed visible.

**Steps:**
1. Long-press to trigger peek.
2. Lift finger immediately after peek appears (no drag, no release gesture).

**Expected:**
- Navigation occurs (lift = intent to open).
- OR overlay dismisses without navigating per product definition — document actual behaviour, must be deterministic.

**Edge cases:**
- Lift at exact threshold boundary → no unexpected double-navigation.

---

## P1 — Home additional scenarios

### HOME-10 — Subscription callout disappears when subscribed [Both]

**Preconditions:** Account goes from lapsed → active subscription in staging.

**Steps:**
1. On home, observe subscription callout pill (visible for lapsed).
2. Purchase subscription.
3. Return to home.

**Expected:** Callout pill no longer shown or shows different copy per `HomeSubscriptionCalloutRules`.

---

### HOME-11 — Home RTL layout [FA language]

**Preconditions:** App language = FA (Persian, RTL).

**Steps:**
1. Launch app in FA.
2. Observe home feed widget rows.

**Expected:**
- Carousel widgets scroll right-to-left.
- Text alignment right.
- Tab bar items mirrored.
- Back affordances point left (LTR) / right (RTL) per platform.

**Edge cases:**
- Switch EN → FA mid-session → layout updates without restart.
- Mixed EN/FA strings in same row render without clipping.

---

### HOME-12 — Home widget tap targets [Both]

**Preconditions:** Home feed loaded.

**Steps:** Tap widget title/header "see all" links (if present).

**Expected:** Navigates to full listing (`ApiVideoListingView` / Android API listing route). Back returns to home at correct scroll position.

---

## P1 — Search additional scenarios

### SRCH-07 — Search with active filter persists on tab switch [Both]

**Preconditions:** Search tab; filter applied (e.g. genre = Drama).

**Steps:**
1. Apply filter.
2. Switch to Home tab.
3. Return to Search tab.

**Expected:** Filter still applied; results still filtered. Filter badge/indicator still shown.

---

### SRCH-08 — Search RTL input [FA language]

**Preconditions:** App language = FA.

**Steps:** Type a Persian query.

**Expected:** RTL text input; cursor at right; results match Persian query correctly.

---

## P1 — Auth additional scenarios

### AUTH-12 — Auth state preserved across background [Both]

**Preconditions:** Mid-auth (on OTP screen).

**Steps:**
1. Background app for 30 seconds.
2. Foreground.

**Expected:** OTP screen still visible. Timer has continued counting down. If expired, resend shown.

**Edge cases:**
- Background > 10 min → session may be invalidated; handle gracefully (restart auth, no silent failure).

---

### AUTH-13 — Guest profile gating [Both]

**Preconditions:** Guest (no session).

**Steps:**
1. Attempt to open profile hub (tap avatar).
2. Attempt to bookmark a video.
3. Attempt to access downloads.

**Expected:** Auth entry presented for each action. After successful login, original action is completed or user is returned to correct screen.

---

### AUTH-14 — PIN lock after app background [Both]

**Preconditions:** PIN-protected profile selected.

**Steps:**
1. Background app for > configured timeout.
2. Foreground.

**Expected:** PIN entry required again before content visible (if PIN re-lock on background is configured). No content visible without PIN.

---

## P1 — VideoContentDetail additional scenarios

### VOD-10 — Related content section [Both]

**Steps:** Scroll to bottom of content detail.

**Expected:** "Related" or "Similar" section shown. Tap item → new detail (not back stack duplicate).

**Edge cases:** Empty related list → section hidden, no crash.

---

### VOD-11 — Tags and flags [Both]

**Preconditions:** Content with genre tags and quality flags (HD, 4K, etc.).

**Expected:** Tags chip row visible. Quality flag badge on thumbnail. Tap tag → search/category (per product).

**Edge cases:** No tags → tag section hidden. Very long tag name → truncated, no overflow.

---

### VOD-12 — Age restriction banner [Both]

**Preconditions:** 18+ rated content.

**Expected:** Age restriction banner visible above watch row. Child profile cannot see watch button.

---

### VOD-13 — Cinema countdown [Both]

**Preconditions:** Cinema online session with time remaining.

**Expected:** `CinemaSessionCountdownBadge` / `VideoContentDetailCinemaExpireCountdown` ticks down in real time. When reaches 0, session expired state shown.

**Edge cases:** Background app → return → countdown is updated to correct remaining time.

---

### VOD-14 — Content detail back stack [Both]

**Steps:**
1. Home → detail A → related → detail B → back.

**Expected:** Returns to detail A, not home. Back again → home.

**Platform notes:** iOS each tab has its own `NavigationPath`; Android uses `NavHost` back stack per tab.

---

## P2 — Player (detailed)

### PLAY-07 — Quality selector in-player [Both]

**Steps:**
1. While playing, open quality selector.
2. Select different quality.

**Expected:** Selector sheet opens mid-play. Video switches to selected quality within ~5s. Sheet closes. Selected quality label updates.

**Edge cases:** Only 1 quality available → selector has single item or is hidden. No quality metadata → auto only.

---

### PLAY-08 — Subtitle selection [Both]

**Steps:**
1. While playing, open subtitle menu (sheet on Android, popover on iOS).
2. Select a Persian or English track.

**Expected:** Subtitles render. Menu labels are Persian on FA locale. Legacy SDH tags map correctly:
- `te` → **انگلیسی (مخصوص ناشنوایان)** (not Telugu)
- `tt` → **فارسی (مخصوص ناشنوایان)** (not Tatar)

Select "Off" / **بدون زیرنویس** → subtitles hidden.

**Implementation refs:** Android `FilmnetPlayerScreen.kt`; iOS `PlayerSubtitleTrackPersianLabel.swift`. See [STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md).

**Edge cases:** No subtitle tracks → subtitle control hidden. Malformed track data → no crash.

---

### PLAY-13 — Audio track labels (legacy `mai`) [Both]

**Steps:**
1. Play content with multiple audio tracks including a default/original track tagged `mai` in HLS.
2. Open audio menu.

**Expected:** The `mai` row shows **پیش فرض** (FA) / **Default** (EN), not «Maithili» or a raw code. Other tracks show Persian locale names (Android) or BCP-47 Persian names (iOS).

**Edge cases:** Single audio track → audio control hidden.

---

### PLAY-09 — Playback speed [iOS]

**Steps:** Open speed selector → choose 1.5×.

**Expected:** Playback speed increases. Speed persists until manually changed (not session-wide).

---

### PLAY-10 — VAST pre-roll [Both]

**Steps:** Open a video that has VAST pre-roll configured in staging.

**Expected:**
1. Pre-roll ad plays before main content.
2. Skip button appears after skip offset (e.g. 5s).
3. Skip → main content plays.
4. Ad impression/tracking URLs fired (verify in network log).

**Edge cases:**
- VAST XML malformed → skip ad, play content directly (no crash).
- Ad network timeout → skip after timeout, play content.
- Empty VAST (`<VAST version="2.0"/>`) → no ad, content plays.
- VAST with no `MediaFile` → skip, content plays.

---

### PLAY-11 — Picture-in-picture [Android]

**Preconditions:** Android 8+; PiP enabled in settings.

**Steps:**
1. Start playback.
2. Tap home button.

**Expected:** PiP window activates. Video continues. Tap PiP → returns to full player. Close PiP → playback stops.

**Edge cases:** PiP while ad playing → ad continues in PiP. Disable PiP permission → graceful fallback (background or pause).

---

### PLAY-12 — Player orientation lock [Android]

**Preconditions:** Playing in compact (portrait) mode.

**Steps:**
1. Rotate device to landscape.
2. Player goes fullscreen.
3. Rotate back to portrait.
4. Player exits fullscreen.

**Expected:** Orientation tracked correctly by `FilmnetPlayerOrientation`. No stuck landscape after exit.

**Edge cases:** Rotate during ad → ad continues, orientation adapts. Tablet in landscape-locked mode → portrait rotation still blocked.

---

## P2 — Downloads (detailed)

### DL-04 — Download while offline [Both]

**Steps:** Disable network, attempt to start new download.

**Expected:** Error shown ("no network"). Download not queued silently. Re-enable network → can start download.

---

### DL-05 — Storage full [Both]

**Steps:** Fill device storage, attempt download.

**Expected:** Storage-full error with clear message. No partial corrupt file left. Retry after freeing space succeeds.

---

### DL-06 — Simultaneous downloads [Both]

**Steps:** Start 3 downloads simultaneously.

**Expected:** All 3 progress independently. No deadlock. Pause one → others continue. Resume → all finish.

---

### DL-07 — Download app-kill resume [Android]

**Steps:**
1. Start download (large file).
2. Force-kill app.
3. Relaunch.

**Expected:** Download resumes from last checkpoint. Progress not reset to 0.

---

## P2 — Packages / Billing (detailed)

### PKG-07 — Plan expiry display [Both]

**Preconditions:** User with subscription expiring in < 7 days.

**Expected:** Expiry warning shown in profile active subscriptions. Renewal CTA visible.

---

### PKG-08 — Gift subscription activation [Both]

**Steps:** Enter valid gift code in packages screen.

**Expected:** Gift subscription applied. Success confirmation. Profile subscription updated.

**Edge cases:** Already-used code → error message. Expired code → error message. Code for different region → error.

---

### PKG-09 — Purchased video entitlement [Both]

**Preconditions:** Account with a single video purchase (not subscription).

**Steps:** Open the purchased video.

**Expected:** Watch button enabled. No subscription prompt. Purchased videos list in profile shows item.

---

## P2 — Localization & RTL (detailed)

### L10N-03 — Number formatting per locale [Both]

**Preconditions:** Switch FA ↔ EN.

**Expected:** In FA: Persian-Indic numerals in dates/times/prices where specified. In EN: Western numerals. No mixed numeral systems in single string.

---

### L10N-04 — String overflow check [Both]

**Preconditions:** EN language (longest strings).

**Steps:** Navigate each screen, observe all buttons, labels, tab bar items.

**Expected:** No text clipping. No ellipsis on critical strings (button labels). Tab bar labels do not overlap icons.

**Edge cases:** System font size set to Accessibility Large → text must remain readable, not overflow containers.

---

### L10N-05 — Date/time locale [Both]

**Expected:**
- FA: dates shown in Solar Hijri calendar (Shamsi).
- EN: Gregorian calendar.
- Time always 24-hour or per locale setting.

---

## P2 — Resilience (detailed)

### RES-06 — Token expiry mid-session [Both]

**Preconditions:** Logged in; staging token set to expire in 30s.

**Steps:** Wait for token expiry. Make any API-gated action (bookmark, load detail).

**Expected:** App silently refreshes token and retries. User is **not** logged out. If refresh fails → auth overlay appears with explanation.

---

### RES-07 — Concurrent API requests [Both]

**Steps:** Rapidly navigate home → detail → back → detail → home.

**Expected:** No duplicate network requests visible. No stale data from previous request replacing current data. No crash from cancelled coroutine/task.

---

### RES-08 — Airplane mode while playing [Both]

**Steps:** Start playback. Enable airplane mode.

**Expected:** Playback continues from buffer as long as buffer lasts. After buffer empties, buffering indicator shown. Re-enable network → playback resumes.

---

### RES-09 — Large content library scroll [Both]

**Steps:** In category detail or search results with 200+ items, scroll to end rapidly.

**Expected:** Pagination fires correctly. No duplicate items. Memory stable (no OOM). Scroll position maintained on back/forward.

---

### RES-10 — Concurrent deep links [Both]

**Steps:** Fire 3 deep links in rapid succession (e.g. adb / simctl × 3).

**Expected:** Final deep link wins. Back stack is sane. No duplicate screens. No crash.

---

## P3 — Monkey / Stress tests

### MONKEY-01 — Random tap navigation [Android]

**Tool:** Android `monkey` runner  
**Command:**
```bash
adb shell monkey -p ir.filmnet.staging --throttle 50 --pct-touch 40 --pct-nav 20 --pct-syskeys 5 -v 5000
```

**Pass criteria:** 0 crashes (`java.lang.RuntimeException`, `ANR`, `NullPointerException`). App still in foreground after 5000 events. Memory < launch baseline + 50 MB.

---

### MONKEY-02 — Rapid tab switching stress [Android + iOS]

**Steps:** Switch between Home / Search / Categories ×200 with 100 ms delay.

**Pass criteria:** No `IllegalStateException` (Android) / `NSInternalInconsistencyException` (iOS). All 3 tabs still functional after test. No memory leak (measured via Instruments / Android Profiler).

---

### MONKEY-03 — Home feed scroll stress [Android + iOS]

**Steps:** Scroll home feed up/down ×50 full passes. Tap random items each pass.

**Pass criteria:** No OOM. Coil/Kingfisher cache not growing unboundedly. No stuck shimmer. No duplicate items.

---

### MONKEY-04 — Player stress [Android]

**Steps:** Open player → seek to random positions ×20 → rotate device ×10 → PiP in/out ×5 → exit player.

**Pass criteria:** No ANR. No black screen stuck. Returns to detail correctly. Orientation reset.

---

### MONKEY-05 — Auth flow stress [Both]

**Steps:** Enter wrong OTP ×5 (force lockout message) → wait for unlock → enter correct OTP → login → logout → repeat ×3.

**Pass criteria:** Lockout message shown every time. Correct OTP accepted after lockout clears. No silent auth state corruption.

---

### MONKEY-06 — Network drop stress [Both]

**Steps:** Load home → enable airplane mode → wait 2s → disable → tap retry ×10 cycles.

**Pass criteria:** Error panel shown every time network drops. Retry always attempts real request. App never permanently stuck in loading state.

---

### MONKEY-07 — Low memory pressure [Android]

**Steps:**
1. Open app, navigate deep (home → detail → player).
2. Fire `ActivityManager.getMemoryInfo()` trim events via `adb shell am send-trim-memory ir.filmnet.staging RUNNING_CRITICAL`.
3. Return to home.

**Pass criteria:** App survives. Caches cleared. Home reloads correctly. No permanent blank screen.

---

### MONKEY-08 — Deep link flood [Both]

**Steps:** Fire 50 deep links in sequence with 200 ms delay:
```bash
for i in $(seq 1 50); do
  adb shell am start -a android.intent.action.VIEW -d "https://filmnet.ir/home"
  sleep 0.2
done
```

**Pass criteria:** App lands on home tab after last link. Back stack has at most 1 entry. No duplicate activities.

---

### MONKEY-09 — Orientation flood [Android]

**Steps:** While on player fullscreen, rotate device ×30 alternating landscape/portrait with 500 ms interval.

**Pass criteria:** No crash. Correct orientation lock respected throughout (landscape when in fullscreen). Controls visible after test.

---

### MONKEY-10 — iOS random tap [iOS]

**Tool:** XCUITest random element tap loop.

**Steps:** For each main screen (Home, Search, Categories, Profile), run 60-second random tap/swipe loop.

**Pass criteria:** 0 crashes (no `XCTAssertFalse` on `!app.state == .runningForeground`). App still responding after 60s.

---

## Edge case matrix (cross-cutting)

The following conditions must be verified for **every** P1 scenario unless explicitly excluded:

| Condition | What to check |
|-----------|--------------|
| **Guest** | Feature gated correctly; auth overlay presented; no crash |
| **Logged in, no subscription** | Free content accessible; paid content shows correct CTA |
| **Active subscription** | All entitled content accessible; no spurious paywalls |
| **Lapsed subscription** | Paywall on premium; renewal CTA shown |
| **Child profile** | 18+ content blocked; kids content surfaced |
| **FA (RTL)** | Layout mirrors correctly; no text clipping; Persian numerals where required |
| **EN (LTR)** | Normal layout; no empty/missing strings |
| **Airplane mode** | Error panel shown; retry works after reconnect |
| **Slow 3G** | Skeleton shown; no spinner-only full-screen; no timeout crash |
| **First install** | No stale data; onboarding/guest state correct |
| **Process death (Android)** | State restored or cleanly reset; no corrupt back stack |
| **Accessibility Large Text** | No text clipping; tappable areas still reachable |
| **VoiceOver / TalkBack** | Meaningful labels; logical focus order |

---

## Reporting template

```
Platform: Android 14 / iOS 17
Build: staging 1.x (build N)
Language: FA
Scenario: DLNK-03
Result: Fail
Steps: ...
Expected: ...
Actual: ...
Logs/Screenshot: ...
```
