---
tags:
  - filmnet
  - qa
aliases:
  - "TEST PLAN"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/TEST_PLAN.md
source_sha: 80e8687d4fd9b74d22438eefc01229f754df4ce1e5b84096e9d23c06c9846663
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet KMP — Master Test Plan

**Audience:** Developers, QA, CI  
**Last updated:** 2026-06-02  
**Status key:** ✅ Done · 🔲 Pending · 🚧 In progress

> **Start here for structure:** [TEST_SECTORS.md](TEST_SECTORS.md) — app divided into **15 sectors** (shell, auth, home, …), each with its own unit tests + UI battery + `run-*-ui-tests.sh` where applicable.

Related docs:
- [TEST_SECTORS.md](TEST_SECTORS.md) — **sector catalog** (primary index)
- [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) — QA scenario ID → automated suites
- [AUTH_TESTS.md](AUTH_TESTS.md) — S02 Auth unit + UI ✅
- [QA_UI_TEST_SCENARIOS.md](./QA_UI_TEST_SCENARIOS.md) — manual + automation steps
- [UI_TESTS_SETUP.md](../ios/UI_TESTS_SETUP.md) — iOS XCUITest setup
- [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) — project rules

---

## How we guarantee edge-case coverage

Every test suite in this plan follows **five coverage lenses** before it is considered complete:

| Lens | Question | Examples |
|------|----------|---------|
| **Boundary values** | What happens at the exact limit? | OTP timer = 0s, password exactly 8 chars, 0 episodes, max profiles |
| **Equivalence classes** | One representative per valid/invalid group | Valid phone / invalid format / empty / whitespace-only |
| **State transitions** | Every state → state edge | Loading→Error→Retry→Loaded, Guest→LoggedIn→ProfileSelected→LoggedOut |
| **Error injection** | Network off, API 4xx/5xx, malformed JSON, null fields | Airplane mode mid-request, server 500, missing `uuid` field |
| **Platform specifics** | RTL, locale, orientation, process death, low memory | FA strings, landscape lock on player, background/foreground after 5 min |

Each test file must cover **all five lenses** for its domain. A test that only covers the happy path is considered **incomplete**.

---

## CI gates (automated)

These run on every PR / push to `main` and `develop` (see [BEST_PRACTICES_GAPS.md](../development/BEST_PRACTICES_GAPS.md)):

| Gate | Command / workflow |
|------|-------------------|
| KMP + Android verification | `./gradlew preCommitVerification` → `pre-commit-verification.yml` |
| iOS build + unit tests + XCUITest | `ios-verification.yml` — `run-ios-unit-tests.sh` then `run-ios-ui-tests.sh` |
| Dependency updates | Dependabot weekly PRs (Gradle, GitHub Actions) |
| Detekt baseline budget | `scripts/verify-detekt-baseline-budget.sh` (inside `preCommitVerification`) |
| iOS localized strings | `scripts/verify-ios-localized-strings.sh` (inside `preCommitVerification`) |

Manual parts below remain **🔲 Pending** until covered by unit, instrumented, or XCUITest files listed in each part.

---

## Sectors (recommended workflow)

Implement and track work **by sector**, not by platform layer. Each sector doc lists suites, tags, env vars, and gaps.

| Sector | UI doc | Run script | UI battery | Unit |
|--------|--------|------------|------------|------|
| S01 Shell | [SHELL_TESTS.md](SHELL_TESTS.md) | `run-shell-ui-tests.sh` | ✅ | 🚧 |
| S02 Auth | [AUTH_TESTS.md](AUTH_TESTS.md) | `run-auth-ui-tests.sh` | 🚧 | ✅ |
| S03 Home | [HOME_TESTS.md](HOME_TESTS.md) | `run-home-ui-tests.sh` | ✅ | ✅ |
| S04 Search | [SEARCH_TESTS.md](SEARCH_TESTS.md) | `run-search-ui-tests.sh` | ✅ | ✅ |
| S05 Category | [CATEGORY_TESTS.md](CATEGORY_TESTS.md) | `run-category-ui-tests.sh` | ✅ | ✅ |
| S06 Video detail | [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md) | `run-video-detail-ui-tests.sh` | ✅ | 🚧 |
| S07 Player | [PLAYER_TESTS.md](PLAYER_TESTS.md) | `run-player-ui-tests.sh` | ✅ | — |
| S08 Profile | [PROFILE_TESTS.md](PROFILE_TESTS.md) | `run-profile-ui-tests.sh` | ✅ | ✅ |
| S09 Packages | [PACKAGES_TESTS.md](PACKAGES_TESTS.md) | `run-packages-ui-tests.sh` | 🚧 | 🚧 |
| S10 Downloads | [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md) | `run-downloads-ui-tests.sh` | ✅ | ✅ |
| S11 Artist | [ARTIST_TESTS.md](ARTIST_TESTS.md) | `run-artist-ui-tests.sh` | 🚧 | — |
| S12 Cinema | [CINEMA_TESTS.md](CINEMA_TESTS.md) | 🔲 | 🔲 | 🚧 |
| S13 International | [INTERNATIONAL_TESTS.md](INTERNATIONAL_TESTS.md) | 🔲 | 🔲 | 🔲 |
| S14 Tablet | [TABLET_TESTS.md](TABLET_TESTS.md) | (tablet AVD in shell/home) | 🚧 | ✅ |
| S15 Cross-cutting | — | `preCommitVerification` | — | 🚧 |

Full detail: [TEST_SECTORS.md](TEST_SECTORS.md).

---

## Legacy implementation order (parts)

Historical Part numbers (1–24) below map to sectors in [TEST_SECTORS.md](TEST_SECTORS.md#legacy-test_plan-parts--sectors). Prefer sector docs for day-to-day work.

| Part | Sector | Platform | Notes |
|------|--------|----------|-------|
| **1** ✅ | S02 Auth | commonTest | [AUTH_TESTS.md](AUTH_TESTS.md) |
| **2** | S08 Profile | commonTest | Profile VMs in `core/auth` |
| **3** | S09 Packages | commonTest | `features/commerce` |
| **4** | S06 Video detail | commonTest | `features/videoContentDetail` |
| **5** | S12 Cinema | commonTest | [CINEMA_TESTS.md](CINEMA_TESTS.md) |
| **6** | S15 | commonTest | Navigation / deeplinks |
| **7** | S15 | commonTest | Localization / design system |
| **8** | S03 Home | commonTest | Widget / filter |
| **9** | S01 + S14 | instrumented | Shell + tablet |
| **10** | S03 Home | instrumented | Home batteries ✅ |
| **11** ✅ | S02 Auth | instrumented | `FilmnetAuthFlowInstrumentedTest` |
| **12** | S08 Profile | instrumented | Profile batteries ✅ |
| **13** | S06 | instrumented | Video detail batteries ✅ |
| **14** | S07 | instrumented | Player batteries ✅ |
| **15** ✅ | S04 Search | instrumented | Search batteries ✅ |
| **16** | S05,S09–S12 | instrumented | Category ✅ · Packages 🚧 · Cinema 🔲 |
| **17** | S01 + S14 | XCUITest | Shell |
| **18** | S03 Home | XCUITest | Home batteries ✅ |
| **19** ✅ | S02 Auth | XCUITest | `FilmnetAuthFlowUITests` |
| **20** | S08 Profile | XCUITest | Profile batteries ✅ |
| **21** | S06 | XCUITest | Video detail ✅ |
| **22** | S07 | XCUITest | Player ✅ |
| **23** | S04–S11 | XCUITest | Search, category, downloads ✅ |
| **24** | S15 | Both | Global stress / monkey |

---

## Part 1 — KMP Unit: Auth

**Location:** `core/auth/src/commonTest/kotlin/ir/filmnet/auth/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `AuthApiImplTest` | API call wiring | — |
| ✅ | `AuthViewModelTest` | Phone entry, OTP submit, password login, error states, session restore | [AUTH_TESTS.md](AUTH_TESTS.md) |
| ✅ | `OtpTtlParserTest` | Countdown, resend eligibility, timer expiry | `core/validation` — was AuthOtpTimerTest |
| ✅ | `ChangePasswordViewModelTest` | Password validation rules | [AUTH_TESTS.md](AUTH_TESTS.md) |
| ✅ | `PhoneNumberValidatorTest` | Iranian number normalisation | `core/validation` — was AuthPhoneFormattingTest |
| ✅ | `AuthViewModelSessionManagementTest` | fetchProfiles failure, logout success/failure | Extends session coverage in AuthViewModel |
| ✅ | `AuthViewModelProfileSelectionTest` | PIN format, wrong PIN, success, same-profile skip | Profile selection via AuthViewModel |

---

## Part 2 — KMP Unit: Profile

**Location:** `features/` (no dedicated profile feature — auth + commerce VMs cover most; add to `core/auth/src/commonTest/` or new profile module)

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `ProfileDetailViewModelTest` | Load, save, delete guards, clearError, gender update, save failure | Full edge matrix still 🔲 |
| ✅ | `AuthViewModelProfileManagementTest` | fetchProfiles success, addProfile at max | Replaces planned `ProfileManagementViewModelTest` |
| ✅ | `ProfileBirthdayDateUtilsTest` | ISO parse/format, picker year range | Jalali leap edges still 🔲 |
| ✅ | `PurchaseHistoryDateUtilsTest` | Invalid ISO, toman formatting, shamsi guard | DST/locale matrix still 🔲 |
| ✅ | `ChangePasswordViewModelTest` | Validation + API error mapping | — |

---

## Part 3 — KMP Unit: Packages / Commerce

**Location:** `features/commerce/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `CommerceProfileViewModelTest` | — | — |
| ✅ | `PackageCouponHighlightTest` | — | — |
| 🔲 | `PackagesViewModelTest` | Plan list load, plan selection, gift code entry, checkout trigger, error states | Empty plan list, 1 plan, all plans trial-only, gift code empty string, gift code > max length, gift code invalid API response, checkout while plan not selected |
| 🔲 | `PackagesFormattingTest` | Price display, period labels | 0 price (free trial), price with discount > 100% (edge), very large price, annual vs monthly label, FA vs EN number formatting |
| 🔲 | `WalletViewModelTest` | Transaction list load, empty wallet, pagination | Empty list, single item, API error, pagination with 0 next page, pagination error on page 2 |

---

## Part 4 — KMP Unit: VideoContentDetail / Player

**Location:** `features/videoContentDetail/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `VideoContentDetailErrorMappingTest` | — | — |
| ✅ | `VideoContentDetailEventDescriptorTest` | — | — |
| ✅ | `ApiVideoListingViewModelTest` | — | — |
| ✅ | `VideoContentDetailViewModelTest` | Load success/failure, toggleBookmark | Retry/404/rapid-fire still 🔲 |
| ✅ | `VideoContentDetailHtmlStripTest` | strip bold/br/nbsp, wrap fragment | Nested tags/RTL still 🔲 |
| ✅ | `TitleSectionIso8601Test` | PT duration, clock display | Malformed ISO edge cases still 🔲 |
| ✅ | `TitleSectionDisplayLogicTest` | Movie lines, season suffix strip | Full series matrix still 🔲 |
| ✅ | `WatchButtonSectionLogicTest` | Guest sign-in, free play, coming soon, access flags | Full cinema/subscriber matrix still 🔲 |
| ✅ | `ProfileContentAgeAccessTest` | Age band boundaries (KMP SSOT) | — |
| ✅ | `PurchaseReturnReferenceTest` | Return ref sanitization | — |
| 🔲 | `EpisodesSectionViewModelTest` | Season switching, episode selection, watched indicator | 0 episodes, 1 season, 20 seasons, currently-watched episode highlighted, episode selection while loading |
| 🔲 | `VideoDetailPlayerBridgeTest` | Play trigger, resume position, quality handoff | Resume from 0, resume from end, quality null → default, player error on open |
| 🔲 | `VideoContentPurchaseReturnTest` | Purchase return flow | Valid ref → entitlement, invalid ref → error (no false entitlement), duplicate ref (idempotent), expired ref |

---

## Part 5 — KMP Unit: CinemaOnline

**Location:** `features/videoContentDetail/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `CinemaOnlineTicketDiscountCodeTest` | — | — |
| ✅ | `CinemaOnlineTicketPurchaseOutcomeTest` | — | — |
| 🔲 | `CinemaOnlineTicketViewModelTest` | Session load, seat selection, countdown expiry, purchase flow | 0 sessions, session sold out, countdown = 0s (expired), double-purchase protection, API error on purchase |
| 🔲 | `CinemaOnlineTicketFormattingTest` | Date/time display, seat label | Midnight session, session in past (should not display), null seat label, Persian calendar date, FA vs EN |

---

## Part 6 — KMP Unit: Navigation / Routing

**Location:** `core/models/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `AppDeepLinkParserTest` | — | — |
| 🔲 | `FilmnetRouteSerializationTest` | All routes round-trip serialise/deserialise | Each `FilmnetRoute` subtype, null optional params, special chars in slug, UUID with uppercase letters |
| 🔲 | `DeepLinkParserEdgeCasesTest` | Malformed URIs, unknown schemes, missing segments | `https://`, empty string, `filmnet://unknown`, extra path segments, query params on content URLs, fragment `#section` ignored |
| 🔲 | `TabNavigationPendingRouteTest` | Deferred route resolution after tab switch | Route pending then expired, route consumed by wrong tab, route for guest cleared on login, route applied after splash |

---

## Part 7 — KMP Unit: Localization / Design system

**Location:** `core/localization/src/commonTest/` and `designSystem/*/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `AppShellPolicyTest` | — | — |
| ✅ | `HomeWidgetLayoutTest` | — | — |
| ✅ | `CategoryLayoutTest` | — | — |
| ✅ | `TabletPresentationPolicyTest` | — | — |
| 🔲 | `LocalizationCompletenessTest` | Every `StringKey` has EN + FA entry, no key mismatch | All enum cases present in both files, no null/empty values, no key in one file missing from other |
| 🔲 | `LocalizationRtlTest` | RTL-sensitive strings | No hard-coded LTR punctuation at start of FA strings, no mixed-direction without Unicode marks, number formatting per locale |
| 🔲 | `DesignTokenExhaustiveTest` | No raw hex in theme tokens | All colour tokens reference design system enum (no `0xFF...` literals in app UI files) |
| 🔲 | `FilmnetShimmerDimensionsTest` | Skeleton placeholder matches real content size | Skeleton height = content row height for each widget type, skeleton count ≥ 1 |

---

## Part 8 — KMP Unit: Widget & filter logic

**Location:** `apps/androidMobileApp/src/...` unit tests or `features/home/src/commonTest/`

| Status | File | Covers | Key edge cases |
|--------|------|--------|---------------|
| ✅ | `WidgetTeaserPeekCoordinatorTest` | canPeek, begin/end peek, tap suppress | Long-press timing is Compose-default; drag-dismiss is iOS-oriented |
| ✅ | `FilterDraftTest` | from/to, isFiltersActive, toggle deselect, round-trip | Apply/reset UX still 🔲 |
| ✅ | `SearchFiltersTest` | Default factory, copy | — |

---

## Part 9 — Android UI: Shell, splash, tablet

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios (see QA doc) | Key edge cases |
|--------|------|------------------------|---------------|
| ✅ | `MainActivityLaunchTest` | SMOKE-01 | — |
| 🔲 | `FilmnetSplashInstrumentedTest` | SMOKE-01 extended | First install (guest splash), returning user (token valid), returning user (token expired → guest), slow network (skeleton visible, no spinner-only) |
| 🔲 | `FilmnetForceUpdateInstrumentedTest` | SMOKE-06 | Blocking overlay cannot be dismissed, optional banner can be dismissed, app usable after optional dismiss |
| ✅ | `FilmnetTabletLayoutInstrumentedTest` | TABLET-01 | Rail visible (landscape expanded tablet AVD), tab round-trip; skips on phone AVD |
| 🔲 | `FilmnetTabletOrientationInstrumentedTest` | TABLET-02 | Landscape on launch, rotate blocked in portrait, player overrides orientation correctly |
| 🔲 | `FilmnetBottomNavInstrumentedTest` | SMOKE-02 extended | Re-tap scrolls to top, rapid tab switching (×10), back from non-home goes to home, back from home = exit prompt |

---

## Part 10 — Android UI: Home & all widgets

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `HomeTabInstrumentedTest` | HOME-03 smoke | Pull-to-refresh/retry still 🔲 |
| ✅ | `HomeWidgetsInstrumentedTest` | Widget sections visible in feed | Per-widget types still 🔲 |
| 🔲 | `MainSliderWidgetInstrumentedTest` | HOME-01 | Auto-scroll timing, manual swipe, single slide (no auto-scroll), tap → detail, broken image → placeholder |
| 🔲 | `CarouselWidgetInstrumentedTest` | HOME-02 | Horizontal scroll, tap navigates, last item visible, rapid tap (deduplication) |
| 🔲 | `PosterWidgetInstrumentedTest` | HOME-02 | Poster image loads, badge (exclusive/new) shown, tap navigates, no image → placeholder |
| 🔲 | `ExclusiveWidgetInstrumentedTest` | HOME-02 | Exclusive badge visible, item tap, 1-item grid |
| 🔲 | `FranchiseWidgetInstrumentedTest` | HOME-02 | Grouping header, tap item |
| 🔲 | `VitrineWidgetInstrumentedTest` | HOME-02 | Grid layout correct, tap navigates |
| 🔲 | `ContinueWatchingWidgetInstrumentedTest` | HOME-03 | Progress bar percentage, resume on tap, dismiss item removes from strip, empty after all dismissed |
| 🔲 | `LiveStreamWidgetInstrumentedTest` | HOME-05 | LIVE badge shown, tap opens player/listing, no URL → error handled |
| 🔲 | `ArtistCarouselWidgetInstrumentedTest` | HOME-02 | Artist name displayed, tap → artist detail |
| 🔲 | `CategoryCarouselWidgetInstrumentedTest` | HOME-02 | Category tile, tap → category detail |
| 🔲 | `PromotedWidgetInstrumentedTest` | HOME-02 | Promoted badge, tap navigates |
| 🔲 | `WidgetTeaserPeekInstrumentedTest` | PEEK-01..04 | Long-press shows peek overlay, tab bar hides during peek, drag down dismisses, release navigates to detail, cancel on lift (no nav), rapid long-press on different items |

---

## Part 11 — Android UI: Auth (complete)

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetGuestAuthInstrumentedTest` | AUTH-01 (entry only) | — |
| 🚧 | `FilmnetAuthOtpInstrumentedTest` | AUTH-02, AUTH-03 | Split from flow — empty/disabled/edit-phone/verify-with-fixture; resend timer + wrong OTP still 🔲 |
| 🚧 | `FilmnetAuthPasswordInstrumentedTest` | AUTH-04 | Split from flow — empty/enabled/short password; show/hide + wrong password still 🔲 |
| 🔲 | `FilmnetAuthSetPasswordInstrumentedTest` | AUTH-05 | Confirm mismatch shows error, weak password all checks shown, success continues to profiles |
| 🔲 | `FilmnetAuthForgotPasswordInstrumentedTest` | AUTH-09 | Full forgot-password OTP → new password flow, cancel mid-flow → returns to password screen |
| 🔲 | `FilmnetAuthProfileSelectionInstrumentedTest` | AUTH-06 | Profile grid items all tappable, PIN sheet on protected profile, wrong PIN shakes + clears, 3 wrong PINs → lockout message |
| 🚧 | `FilmnetAuthSessionManagementInstrumentedTest` | AUTH-07 | Split suite + session tags — screen/remove/row selection; revoke-all + empty list still 🔲 |
| 🔲 | `FilmnetAuthPinEntryInstrumentedTest` | AUTH-06 extended | PIN sheet appears on protected profile, 4-digit entry, backspace, correct PIN → home, rapid entry |

---

## Part 12 — Android UI: Profile (complete)

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `ProfileHubInstrumentedTest` | PROF-01 hub rows visible | Pre-logged-in smoke |
| ✅ | `FilmnetProfileFlowInstrumentedTest` | Opens profile overlay | — |
| ✅ | `FilmnetProfileCompletenessInstrumentedTest` | PROF-01..11 hub + sub-screens + deep links | Office fixtures via `./scripts/run-profile-ui-tests.sh` |
| ✅ | `FilmnetProfileExtendedInstrumentedTest` | Dismiss, logout cancel, deep-link variants, profile switch | Multi-profile + PIN env for PROF-09 |
| ✅ | `FilmnetProfileStressInstrumentedTest` | Rapid open/close, hub row loops, deep-link flood | Tunable via `FILMNET_UI_TEST_PROFILE_*` |
| ✅ | `FilmnetProfileMonkeyInstrumentedTest` | Pseudo-random hub taps + back ×120 | Pass = no crash |
| ✅ | `FilmnetProfileGuestInstrumentedTest` | Guest gating + deep-link flood | Requires cleared app |
| 🔲 | `ProfileDetailInstrumentedTest` | — | Edit name (save/cancel), change avatar selection, birthday picker opens/closes, save shows success, API error shows toast |
| 🔲 | `ProfileManagementInstrumentedTest` | — | Add profile sheet opens, profile listed, delete with confirmation, pin lock toggle, max profiles disables add |
| 🔲 | `BookmarksInstrumentedTest` | PROF-02 | Bookmark list loads, remove bookmark → list updates, empty state shows, tap → navigates to detail |
| 🔲 | `WatchHistoryInstrumentedTest` | PROF-03 | History list loads, tap → detail, empty state |
| 🔲 | `ContinueWatchingInstrumentedTest` | HOME-04 | Grid shows in-progress items, progress bar visible, tap → detail with resume offset |
| 🔲 | `PurchaseHistoryInstrumentedTest` | PROF-05 | Transaction list loads, date formatted, empty state |
| 🔲 | `PurchasedVideosInstrumentedTest` | PROF-07 | Purchased list loads, tap → detail, empty state |
| 🔲 | `WalletTransactionsInstrumentedTest` | PROF-06 | Wallet list loads, amounts formatted, empty state |
| 🔲 | `ActiveSubscriptionsInstrumentedTest` | PROF-04 | Current plan shown, expiry date displayed, cancel subscription if allowed |
| 🔲 | `ChangePasswordInstrumentedTest` | AUTH-09 | Old password field, new/confirm, validation errors, success banner |

---

## Part 13 — Android UI: VideoContentDetail

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetVideoContentDetailInstrumentedTest` | DLNK-06 | Content deep link opens detail shell |
| ✅ | `FilmnetVideoDetailCompletenessInstrumentedTest` | VOD-01..05 | Load/error/retry, watch, bookmark, episodes — office fixtures via `./scripts/run-video-detail-ui-tests.sh` |
| ✅ | `FilmnetVideoDetailExtendedInstrumentedTest` | VOD-08, deep links | Slug/no-slug, guest watch → auth, invalid content error |
| ✅ | `FilmnetVideoDetailStressInstrumentedTest` | — | Deep-link flood, rapid open/close/back |
| ✅ | `FilmnetVideoDetailMonkeyInstrumentedTest` | — | Pseudo-random tagged taps ×120 |
| ✅ | `FilmnetVideoDetailGuestInstrumentedTest` | VOD-08 guest | Deep link shell, flood, invalid content |
| 🔲 | `VideoContentDetailLoadInstrumentedTest` | VOD-01 | Shimmer → loaded (partially covered by completeness) |
| 🔲 | `VideoContentDetailMovieInstrumentedTest` | VOD-01, VOD-04 | Title/metadata visible, watch button state (free/subscribed/guest), bookmark toggle, tags and flags shown |
| 🔲 | `VideoContentDetailSeriesInstrumentedTest` | VOD-05 | Season tab switches, episode list scrollable, episode tap, currently-watched highlighted |
| 🔲 | `VideoContentDetailArtistsInstrumentedTest` | — | Artist section visible, tap → artist detail, no artists → section hidden |
| 🔲 | `VideoContentDetailCommentsInstrumentedTest` | — | Comments load, empty comments state, scroll through comments |
| 🔲 | `VideoContentDetailQualityInstrumentedTest` | — | Quality selector sheet opens, select quality, sheet dismisses, selection reflected |
| 🔲 | `VideoContentDetailBundleTabsInstrumentedTest` | — | Bundle tabs switch content section, 1 tab = no tab bar |
| 🔲 | `VideoContentDetailAgeGateInstrumentedTest` | — | 18+ content + child profile blocked, message shown, switch profile to adult → unblocked |

---

## Part 14 — Android UI: Player

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetPlayerCompletenessInstrumentedTest` | PLAY-01..04, PLAY-07/09 | Launch, controls, pause, back → detail, quality/speed sheets, lock/unlock — `./scripts/run-player-ui-tests.sh` |
| ✅ | `FilmnetPlayerExtendedInstrumentedTest` | PLAY-03, PLAY-08 | Seek ±10s, guest watch → auth, back preserves shell |
| ✅ | `FilmnetPlayerStressInstrumentedTest` | — | Rapid watch → player → back loops |
| ✅ | `FilmnetPlayerMonkeyInstrumentedTest` | — | Tagged player chrome taps ×120 |
| ✅ | `FilmnetPlayerGuestInstrumentedTest` | PLAY-05 guest | Guest never reaches player |
| 🔲 | `FilmnetPlayerLaunchInstrumentedTest` | PLAY-01, PLAY-02 | Legacy name — covered by completeness battery |
| 🔲 | `FilmnetPlayerFullscreenInstrumentedTest` | PLAY-04 | Orientation — manual/emulator flaky |
| 🔲 | `FilmnetPlayerPipInstrumentedTest` | PLAY-06, PLAY-11 | PiP — device/OS dependent |
| 🔲 | `FilmnetPlayerOrientationInstrumentedTest` | PLAY-12 | Landscape lock matrix |
| 🔲 | `FilmnetPlayerVastAdsInstrumentedTest` | PLAY-10 | VAST pre-roll timing |
| 🔲 | `FilmnetPlayerResumeInstrumentedTest` | VOD-02 | Android auto-seeks; iOS resume dialog in detail flow |

---

## Part 15 — Android UI: Search (complete)

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetSearchInstrumentedTest` | SRCH-01 (basic) | Field + filter smoke |
| ✅ | `FilmnetSearchCompletenessInstrumentedTest` | SRCH-01 | Query debounce, results load, empty prompt |
| ✅ | `FilmnetSearchFilterInstrumentedTest` | SRCH-03, SRCH-07 | Filter sheet, catalog options, tab persistence |
| ✅ | `FilmnetSearchExtendedInstrumentedTest` | SRCH-02/04/06/08 | Clear, detail nav, stack isolation, Persian query |
| ✅ | `FilmnetSearchStressInstrumentedTest` | — | Rapid query + filter loops |
| ✅ | `FilmnetSearchMonkeyInstrumentedTest` | — | Tagged search chrome taps ×120 |
| ✅ | `FilmnetSearchGuestInstrumentedTest` | Guest | Guest search without auth — `./scripts/run-search-ui-tests.sh` |
| ✅ | `FilmnetSearchEmptyStateInstrumentedTest` | SRCH-05 | Placeholder, no-results, offline hook, network drop + retry |
| ✅ | `FilmnetSearchPaginationInstrumentedTest` | — | Scroll load-more sentinel |

---

## Part 16 — Android UI: Remaining screens

**Location:** `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| 🔲 | `ArtistDetailInstrumentedTest` | — | Artist bio, content list, tap → detail, empty content list |
| ✅ | `FilmnetCategoriesCompletenessInstrumentedTest` | CAT-01/02 | Grid load, type segments — `./scripts/run-category-ui-tests.sh` |
| ✅ | `FilmnetCategoryDetailCompletenessInstrumentedTest` | CAT-03 | Listing load, title/grid |
| ✅ | `FilmnetCategoryDetailExtendedInstrumentedTest` | CAT-03/06 | Video → detail, back, tab isolation |
| ✅ | `FilmnetCategoryDetailEmptyStateInstrumentedTest` | CAT-05 | Offline hook, retry, tab network drop |
| ✅ | `FilmnetCategoryDetailPaginationInstrumentedTest` | CAT-03 | Scroll load-more |
| ✅ | `FilmnetCategoryGuestInstrumentedTest` | Guest | Guest tab + detail |
| ✅ | `FilmnetCategoryStressInstrumentedTest` | — | Rapid open/close + segment loops |
| ✅ | `FilmnetCategoryMonkeyInstrumentedTest` | — | Tagged category chrome taps ×120 |
| ✅ | `FilmnetDownloads*InstrumentedTest` | DL-01..03 | Deep link, tabs, empty, fixture pause/resume, play shell, stress, monkey |
| 🔲 | `PackagesInstrumentedTest` | PKG-01..04 | Plan list, select plan, gift code input, invalid code error, Play Billing / web checkout |
| 🔲 | `CinemaOnlineTicketInstrumentedTest` | VOD-07 | Session list, seat picker, countdown shown, purchase button |

---

## Part 17 — iOS XCUITest: Shell, splash, tablet

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetLaunchUITests` | SMOKE-01 | — |
| 🔲 | `FilmnetSplashUITests` | SMOKE-01 extended | Guest splash, returning user, slow network skeleton |
| 🔲 | `FilmnetForceUpdateUITests` | SMOKE-06 | Blocking overlay not dismissible, optional banner dismissible |
| 🔲 | `FilmnetTabletLayoutUITests` | TABLET-01 | iPad nav rail visible, bottom bar hidden, all rail items |
| 🔲 | `FilmnetBottomNavUITests` | SMOKE-02 extended | Re-tap scrolls to top, rapid tab switching, back from non-home |

---

## Part 18 — iOS XCUITest: Home & all widgets

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| 🔲 | `HomeViewUITests` | SMOKE-03 | Feed loads, shimmer, pull-to-refresh, error + retry |
| 🔲 | `MainSliderWidgetUITests` | HOME-01 | Auto-scroll, tap navigates, single slide |
| 🔲 | `CarouselWidgetUITests` | HOME-02 | Swipe, tap item |
| 🔲 | `PosterWidgetUITests` | HOME-02 | Image, badge, tap |
| 🔲 | `ExclusiveWidgetUITests` | HOME-02 | Badge, tap |
| 🔲 | `FranchiseWidgetUITests` | HOME-02 | Grouping, tap |
| 🔲 | `VitrineWidgetUITests` | HOME-02 | Grid, tap |
| 🔲 | `ContinueWatchingWidgetUITests` | HOME-03 | Progress, resume, dismiss |
| 🔲 | `LiveStreamWidgetUITests` | HOME-05 | LIVE badge, tap |
| 🔲 | `ArtistCarouselWidgetUITests` | HOME-02 | Tap → detail |
| 🔲 | `CategoryCarouselWidgetUITests` | HOME-02 | Tap → detail |
| 🔲 | `PromotedWidgetUITests` | HOME-02 | Badge, tap |
| 🔲 | `WidgetTeaserPeekUITests` | PEEK-01..04 | Long-press peek, drag dismiss, release navigate, tab bar hides |

---

## Part 19 — iOS XCUITest: Auth (complete)

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetGuestAuthUITests` | AUTH-01 (entry only) | — |
| 🚧 | `FilmnetAuthOtpUITests` | AUTH-02, AUTH-03 | Split from flow — parity with Android OTP suite |
| 🚧 | `FilmnetAuthPasswordUITests` | AUTH-04, AUTH-05 | Split from flow — parity with Android password suite |
| 🔲 | `FilmnetAuthProfileSelectionUITests` | AUTH-06 | Profile grid, PIN sheet, wrong PIN, lockout |
| 🚧 | `FilmnetAuthSessionManagementUITests` | AUTH-07 | Split suite + session a11y IDs |
| 🔲 | `FilmnetAuthForgotPasswordUITests` | AUTH-09 | Full forgot-password flow |
| 🔲 | `FilmnetAuthBackStackUITests` | AUTH-10 | Back at each auth step, swipe-dismiss on sheet |

---

## Part 20 — iOS XCUITest: Profile (complete)

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetProfileCompletenessUITests` | PROF-01, 02, 03, 05, 08, 09 | Android-only hub rows pending iOS parity |
| ✅ | `FilmnetProfileExtendedUITests` | Logout cancel, account card, management back | — |
| ✅ | `FilmnetProfileStressUITests` | Rapid open/close, hub row loops | Tunable iterations |
| ✅ | `FilmnetProfileMonkeyUITests` | Random hub taps ×120 | Pass = no crash |
| ✅ | `FilmnetProfileGuestUITests` | Guest gating | Requires cleared simulator |
| ✅ | `FilmnetProfileFlowUITests` | Opens profile overlay | — |
| ✅ | `FilmnetProfileHubUITests` | PROF-01 hub rows (authenticated) | Pre-logged-in smoke |
| ✅ | `FilmnetHomeFeedUITests` | Home feed list after launch | — |
| 🔲 | `ProfileDetailUITests` | — | Edit name, avatar, birthday, save |
| 🔲 | `BookmarksUITests` | PROF-02 | List, remove, empty |
| 🔲 | `WatchHistoryUITests` | PROF-03 | List, delete, empty |
| 🔲 | `ContinueWatchingUITests` | HOME-04 | Progress, resume |
| 🔲 | `PurchaseHistoryUITests` | PROF-05 | List, empty |
| 🔲 | `PackagesUITests` | PKG-01, PKG-02, PKG-05 | Plan list, gift code, StoreKit |
| 🔲 | `ChangePasswordUITests` | AUTH-09 | Validation, success |
| 🔲 | `ActiveSubscriptionsUITests` | PROF-04 | Plan shown, expiry |

---

## Part 21 — iOS XCUITest: VideoContentDetail

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetVideoDetailCompletenessUITests` | VOD-01..05 | Load, error, retry, watch, bookmark, episodes — `FILMNET_UI_TEST_CONTENT_ID` on office network |
| ✅ | `FilmnetVideoDetailExtendedUITests` | VOD-08, deep links | Slug/no-slug, guest watch → auth |
| ✅ | `FilmnetVideoDetailStressUITests` | — | Rapid open/close/back relaunch loop |
| ✅ | `FilmnetVideoDetailMonkeyUITests` | — | Tagged tap monkey |
| ✅ | `FilmnetVideoDetailGuestUITests` | Guest | Deep link shell, invalid content |
| 🔲 | `VideoContentDetailUITests` | VOD-01, VOD-04 | Legacy name — superseded by completeness battery |
| 🔲 | `VideoContentDetailSeriesUITests` | VOD-05 | Season/episode tabs (partially in completeness) |
| 🔲 | `VideoContentDetailArtistsUITests` | — | Artist section, tap |
| 🔲 | `VideoContentDetailQualityUITests` | — | Quality sheet |
| 🔲 | `VideoContentDetailAgeGateUITests` | — | Child profile blocked |
| 🔲 | `CinemaOnlineTicketUITests` | VOD-07 | Session, countdown, purchase |

---

## Part 22 — iOS XCUITest: Player

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| ✅ | `FilmnetPlayerCompletenessUITests` | PLAY-01..04, PLAY-07/08/09 | Launch, controls, pause, sheets, lock/unlock — `FILMNET_UI_TEST_CONTENT_ID` |
| ✅ | `FilmnetPlayerExtendedUITests` | PLAY-03, PLAY-08 | Seek ±10s, guest gating, shell preserved after dismiss |
| ✅ | `FilmnetPlayerStressUITests` | — | Rapid open/close player loop |
| ✅ | `FilmnetPlayerMonkeyUITests` | — | Tagged chrome monkey |
| ✅ | `FilmnetPlayerGuestUITests` | Guest | Watch never opens player |
| 🔲 | `VideoPlayerUITests` | PLAY-01..04 | Legacy name — superseded by completeness battery |
| 🔲 | `VideoPlayerResumeUITests` | VOD-02 | Needs watch-progress fixture > 5s |
| 🔲 | `VideoPlayerVastUITests` | PLAY-10 | VAST pre-roll |
| 🔲 | `VideoPlayerSubtitleUITests` | PLAY-08 | Subtitle popover selection |

---

## Part 23 — iOS XCUITest: Remaining screens

**Location:** `apps/iosApp/iosAppUITests/`

| Status | File | Scenarios | Key edge cases |
|--------|------|-----------|---------------|
| 🔲 | `ArtistDetailUITests` | — | Bio, content list, empty list, tap |
| ✅ | `FilmnetCategoriesCompletenessUITests` | CAT-01 | Grid load — `./scripts/run-category-ui-tests.sh` |
| ✅ | `FilmnetCategoryDetailCompletenessUITests` | CAT-03 | Listing load |
| ✅ | `FilmnetCategoryDetailExtendedUITests` | CAT-03/06 | Video → detail, tab isolation |
| ✅ | `FilmnetCategoryDetailEmptyUITests` | CAT-05 | Offline hook + retry |
| ✅ | `FilmnetCategoryDetailPaginationUITests` | CAT-03 | Scroll load-more |
| ✅ | `FilmnetCategoryGuestUITests` | Guest | Guest tab browse |
| ✅ | `FilmnetCategoryStressUITests` | — | Rapid open/close |
| ✅ | `FilmnetCategoryMonkeyUITests` | — | Tagged taps |
| ✅ | `FilmnetDownloads*UITests` | DL-01..03 | Deep link, tabs, fixture pause/resume, play shell, stress, monkey |
| ✅ | `FilmnetSearchUITests` | SRCH-01 smoke | Field + filter |
| ✅ | `FilmnetSearchCompletenessUITests` | SRCH-01 | Query, results, empty prompt |
| ✅ | `FilmnetSearchFilterUITests` | SRCH-03 | Filter sheet apply, active badge |
| ✅ | `FilmnetSearchExtendedUITests` | SRCH-02/05 | Clear, no-results, pagination scroll |
| ✅ | `FilmnetSearchStressUITests` | — | Rapid query/filter loop |
| ✅ | `FilmnetSearchMonkeyUITests` | — | Tagged taps |
| ✅ | `FilmnetSearchGuestUITests` | Guest | Guest search |
| ✅ | `FilmnetSearchEmptyUITests` | SRCH-05 | Placeholder, no-results, offline hook + retry |
| ✅ | `FilmnetSearchPaginationUITests` | — | Scroll load-more |

---

## Part 24 — Monkey / Stress Tests

**Location:**  
Android: `apps/androidMobileApp/src/androidInstrumentedTest/kotlin/ir/filmnet/monkey/`  
iOS: `apps/iosApp/iosAppUITests/` (stress subdirectory)

| Status | File | Platform | What it does | Pass criteria |
|--------|------|----------|-------------|---------------|
| ✅ | `FilmnetProfileMonkeyInstrumentedTest` | Android | Pseudo-random profile hub tagged taps + back ×120 | No crash, still logged in |
| ✅ | `FilmnetProfileStressInstrumentedTest` | Android | Rapid avatar open/close ×40, hub row loops, deep-link flood | No crash / ANR |
| ✅ | `FilmnetProfileMonkeyUITests` | iOS | Random hub button taps ×120 | No crash |
| ✅ | `FilmnetProfileStressUITests` | iOS | Rapid open/close, hub navigation loops | No crash |
| 🔲 | `FilmnetMonkeyNavigationTest` | Android | Rapid tab switching ×200, random back presses ×100 | No crash, no `IllegalStateException`, memory < baseline + 20 MB |
| 🔲 | `FilmnetWidgetFeedStressTest` | Android | Scroll home feed ×50 full passes up/down | No OOM, Coil cache stable, no stuck shimmer |
| ✅ | `FilmnetPlayerStressInstrumentedTest` | Android | Watch → player → back rapid loop | No crash, returns to detail |
| ✅ | `FilmnetPlayerMonkeyInstrumentedTest` | Android | Tagged player chrome taps ×120 | Pass = no crash |
| ✅ | `FilmnetPlayerStressUITests` | iOS | Rapid player open/close | No crash |
| ✅ | `FilmnetPlayerMonkeyUITests` | iOS | Random player chrome taps | No crash |
| 🔲 | `FilmnetPlayerStressTest` | Android | Play → seek random ×20 → rotate ×10 → PiP in/out ×5 | Legacy MONKEY-04 — PiP/rotate device-dependent |
| 🔲 | `FilmnetAuthFlowStressTest` | Both | Wrong OTP ×5 (lockout) → correct recovery | Lockout message shown, correct recovery, no silent fail |
| 🔲 | `FilmnetNetworkDropTest` | Both | Toggle airplane mode mid-request ×10 | Error panel shown each time, retry recovers, no crash |
| 🔲 | `FilmnetLowMemoryTest` | Android | Fire `onTrimMemory(TRIM_MEMORY_CRITICAL)` | Caches cleared, app alive, reload works |
| 🔲 | `FilmnetDeepLinkFloodTest` | Both | 50 rapid deep links in sequence | Correct final destination, back stack sane, no duplicate screens |
| 🔲 | `FilmnetOrientationFloodTest` | Android | Rotate ×30 while on player | No crash, orientation locks respected throughout |
| 🔲 | `FilmnetMonkeyHomeUITest` | iOS | Random tap/swipe loop on Home ×60s | No crash, no hang |
| ✅ | `FilmnetSearchStressInstrumentedTest` | Android | Rapid query + filter loops | No crash |
| ✅ | `FilmnetSearchMonkeyInstrumentedTest` | Android | Tagged search chrome taps ×120 | Pass = no crash |
| ✅ | `FilmnetSearchStressUITests` | iOS | Rapid query/filter loop | No crash |
| ✅ | `FilmnetSearchMonkeyUITests` | iOS | Random search chrome taps | No crash |
| 🔲 | `FilmnetMonkeySearchUITest` | iOS | Random tap/swipe on Search ×60s | Legacy MONKEY-05 — superseded by monkey battery |

---

## How to run all tests

### KMP unit tests (all platforms)
```bash
./gradlew testDebugUnitTest            # Android unit
./gradlew :core:auth:commonTest        # KMP common (example)
./gradlew allTests                     # all KMP modules
```

### Android instrumented
```bash
./gradlew :apps:androidMobileApp:connectedStagingDebugAndroidTest
```

### iOS XCUITest
```bash
./scripts/run-ios-ui-tests.sh
```

### Monkey (Android)
```bash
adb shell monkey -p ir.filmnet.staging --throttle 50 -v 5000
```

---

## Progress tracking

Update status column above as each part is implemented. When a part is fully ✅:
1. Mark the part row ✅ in the table at the top.
2. Run `./gradlew preCommitVerification` (Android) or build + test on iOS.
3. Update `QA_UI_TEST_SCENARIOS.md` automation table to reflect new automated coverage.
