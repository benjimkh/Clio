---
tags:
  - filmnet
  - qa
aliases:
  - "UI TEST BATTERY"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/UI_TEST_BATTERY.md
source_sha: 40999be91d932044ba9a144ce014ad70a4bbb3bb974ffd4a8da7ed4a768ddca9
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# UI test battery — master coverage map

**Sector index:** [TEST_SECTORS.md](TEST_SECTORS.md) — 15 product sectors, each with its own `*_TESTS.md` and `run-*-ui-tests.sh`.

This file maps **QA scenario IDs → tests** per sector and consolidates **known holes** so nothing is silent.

## Run all sector batteries

```bash
./scripts/run-profile-ui-tests.sh
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-video-detail-ui-tests.sh
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
./scripts/run-search-ui-tests.sh
./scripts/run-category-ui-tests.sh
./scripts/run-downloads-ui-tests.sh
./scripts/run-home-ui-tests.sh
./scripts/run-shell-ui-tests.sh
./scripts/run-packages-ui-tests.sh
./scripts/run-artist-ui-tests.sh
./scripts/run-all-ui-tests.sh

# iOS (optional)
FILMNET_RUN_IOS_PROFILE_TESTS=1 ./scripts/run-profile-ui-tests.sh
FILMNET_RUN_IOS_VIDEO_DETAIL_TESTS=1 FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-video-detail-ui-tests.sh
FILMNET_RUN_IOS_PLAYER_TESTS=1 FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
FILMNET_RUN_IOS_SEARCH_TESTS=1 ./scripts/run-search-ui-tests.sh
FILMNET_RUN_IOS_CATEGORY_TESTS=1 ./scripts/run-category-ui-tests.sh
FILMNET_RUN_IOS_DOWNLOADS_TESTS=1 ./scripts/run-downloads-ui-tests.sh
```

| Sector | Android script | iOS env flag | Detail doc |
|--------|----------------|--------------|------------|
| Profile | `run-profile-ui-tests.sh` | `FILMNET_RUN_IOS_PROFILE_TESTS=1` | [PROFILE_TESTS.md](PROFILE_TESTS.md) |
| Video detail | `run-video-detail-ui-tests.sh` | `FILMNET_RUN_IOS_VIDEO_DETAIL_TESTS=1` | [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md) |
| Player | `run-player-ui-tests.sh` | `FILMNET_RUN_IOS_PLAYER_TESTS=1` | [PLAYER_TESTS.md](PLAYER_TESTS.md) |
| Search | `run-search-ui-tests.sh` | `FILMNET_RUN_IOS_SEARCH_TESTS=1` | [SEARCH_TESTS.md](SEARCH_TESTS.md) |
| Category | `run-category-ui-tests.sh` | `FILMNET_RUN_IOS_CATEGORY_TESTS=1` | [CATEGORY_TESTS.md](CATEGORY_TESTS.md) |
| Downloads | `run-downloads-ui-tests.sh` | `FILMNET_RUN_IOS_DOWNLOADS_TESTS=1` | [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md) |
| Home / widgets | `run-home-ui-tests.sh` | `FILMNET_RUN_IOS_HOME_TESTS=1` | [HOME_TESTS.md](HOME_TESTS.md) |
| Shell | `run-shell-ui-tests.sh` | `FILMNET_RUN_IOS_SHELL_TESTS=1` | [SHELL_TESTS.md](SHELL_TESTS.md) |
| Packages | `run-packages-ui-tests.sh` | `FILMNET_RUN_IOS_PACKAGES_TESTS=1` | [PACKAGES_TESTS.md](PACKAGES_TESTS.md) |
| Artist detail | `run-artist-ui-tests.sh` | `FILMNET_RUN_IOS_ARTIST_TESTS=1` | [ARTIST_TESTS.md](ARTIST_TESTS.md) |

---

## Profile (PROF-01..11) — ceiling ~98%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| PROF-01 | Hub rows | ✅ Completeness | ✅ Completeness | |
| PROF-02 | Bookmarks screen | ✅ Completeness (open) + Depth (remove) | ✅ Completeness (open) + Depth (remove) | KMP `UiTestBookmarksGate` fixture |
| PROF-03 | Watch history | ✅ Completeness (open) + Depth (→ detail) | ✅ Completeness (open) + Depth (→ detail) | KMP `UiTestWatchHistoryGate` fixture |
| PROF-04 | Active subscriptions | ✅ Completeness (open) | ✅ Completeness (open) | Cancel sub 🔲 billing sandbox |
| PROF-05 | Purchase history | ✅ Completeness | ✅ Completeness | |
| PROF-06 | Wallet | ✅ Completeness | ✅ Completeness | |
| PROF-07 | Purchased videos | ✅ Completeness | ✅ Completeness | Listing shell on iOS |
| PROF-08 | Support | ✅ Completeness | ✅ Completeness | |
| PROF-09 | Profile switch | ✅ Extended + Depth (PIN when configured) | ✅ Extended + Depth (PIN when configured) | Needs `FILMNET_UI_TEST_PROFILE_PIN` when locked |
| PROF-10 | Deep link guest | ✅ Completeness + Guest | ✅ Completeness + Guest | |
| PROF-11 | Deep link logged in | ✅ Completeness + Extended | ✅ Completeness + Extended | |

**Layer battery:** Guest · Completeness · Extended · Stress · Monkey · Smoke — all present both platforms (iOS smoke via Hub/Flow).

---

## Video detail (VOD-01..09) — ceiling ~95%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| VOD-01 | Layout / load / error / back | ✅ Completeness + Extended | ✅ Completeness + Extended | |
| VOD-02 | Watch → player | 🔲 detail battery | 🔲 detail battery | **Player sector** (PLAY-01); iOS resume 🔲 progress fixture |
| VOD-03 | Not entitled → packages | 🔲 | 🔲 | Billing sandbox |
| VOD-04 | Bookmark toggle | ✅ Completeness (visible/tap) | ✅ Completeness | Sync with profile list 🔲 |
| VOD-05 | Episodes (series) | ✅ Completeness (fixture) | ✅ Completeness (fixture) | Needs `FILMNET_UI_TEST_SERIES_CONTENT_ID` |
| VOD-06 | Purchase return ref | 🔲 | 🔲 | Deterministic ref fixture |
| VOD-07 | Cinema ticket | 🔲 | 🔲 | Part 16 Category/Cinema sector |
| VOD-08 | Guest watch → auth | ✅ Extended + Guest | ✅ Extended + Guest | |
| VOD-09 | Next episode autoplay | 🔲 | 🔲 | Player end-state fixture |

**Layer battery:** Guest · Completeness · Extended · Stress · Monkey · Smoke (Android deep-link smoke).

---

## Player (PLAY-01..12) — ceiling ~92%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| PLAY-01 | Start playback | ✅ Completeness | ✅ Completeness | Needs `FILMNET_UI_TEST_CONTENT_ID` |
| PLAY-02 | Pause / resume | ✅ Completeness | ✅ Completeness | Custom transport `player_play_pause` |
| PLAY-03 | Seek ±10s | ✅ Extended | ✅ Extended | Tagged `player_seek_back` / `player_seek_forward` |
| PLAY-04 | Exit → detail | ✅ Completeness + Extended | ✅ Completeness | |
| PLAY-05 | Locked / unentitled | 🔲 | 🔲 | Billing sandbox |
| PLAY-06 | Background audio | 🔲 | 🔲 | OS-level |
| PLAY-07 | Quality sheet | ✅ Completeness | ✅ Completeness | Skips when quality button hidden (offline / single track) |
| PLAY-08 | Subtitle | ✅ Completeness | ✅ Completeness | Skips when content has no subtitle tracks |
| PLAY-09 | Speed | ✅ Completeness | ✅ Completeness | Sheet open/dismiss on both platforms |
| PLAY-10 | VAST pre-roll | 🔲 | 🔲 | Ad network timing |
| PLAY-11 | PiP | 🔲 | 🔲 | Device/OS |
| PLAY-12 | Orientation lock | 🔲 | 🔲 | Emulator flaky |

**Layer battery:** Guest · Completeness · Extended · Stress · Monkey — all present both platforms.

---

## Search (SRCH-01..08) — ceiling ~97%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| SRCH-01 | Debounce + results | ✅ Completeness + Smoke | ✅ Completeness + Smoke | |
| SRCH-02 | Clear query | ✅ Extended | ✅ Extended | |
| SRCH-03 | Filter sheet | ✅ Filter | ✅ Filter | Catalog type/subtitle/order tagged |
| SRCH-04 | Result → detail | ✅ Extended | ✅ Extended | |
| SRCH-05 | Offline / error + retry | ✅ EmptyState (hook + Android network drop) | ✅ EmptyState (KMP hook) | iOS real airplane 🔲 |
| SRCH-06 | Stack isolation (tab switch) | ✅ Extended | ✅ Extended | Detail or feed after tab switch; no crash |
| SRCH-07 | Filter persists tab switch | ✅ Filter | ✅ Filter | |
| SRCH-08 | Persian / RTL input | ✅ Extended | ✅ Extended | Cursor pixels 🔲 visual QA |

**Layer battery:** Guest · Completeness · Filter · Extended · Empty · Pagination · Stress · Monkey · Smoke — all present both platforms.

---

## Category (CAT-01..05) — ceiling ~99%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| CAT-01 | Grid load | ✅ Completeness | ✅ Completeness | Shimmer → grid |
| CAT-02 | Type segments | ✅ Completeness | 🔲 Picker semantics | iOS segmented `Picker` — grid stays visible on Android |
| CAT-03 | Category detail | ✅ Detail Completeness/Extended/Pagination | ✅ Detail Completeness/Extended/Pagination | Grid, title, video → detail |
| CAT-04 | Pull to refresh | 🔲 gesture | 🔲 gesture | Retry + re-open covers reload paths |
| CAT-05 | Empty & error | ✅ EmptyState (hook + Android network drop) | ✅ EmptyState (KMP hook) | iOS tab airplane 🔲 |

**Layer battery:** Guest · Tab Completeness · Detail Completeness · Extended · Empty · Pagination · Stress · Monkey — all present both platforms.

**KMP unit:** `CategoryViewModelTest`, `CategoryDetailViewModelTest`, `CategoryDetailStateTest`, `FetchCategoryDetailUseCaseTest`, `LoadMoreCategoryDetailUseCaseTest`.

---

## Downloads (DL-01..03) — ceiling ~96%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| DL-01 | Deep link → downloads | ✅ Completeness + Guest | ✅ Completeness + Guest | `filmnet://offlinevideolist` |
| DL-01 | Tabs + empty states | ✅ Completeness | ✅ Completeness | Downloaded / downloading |
| DL-02 | Pause / resume | ✅ Actions (fixture gate) | ✅ Actions | In-memory `UiTestDownloadsGate` |
| DL-03 | Play offline item | ✅ Playback (player shell) | ✅ Playback | Minimal mp4 fixture — shell only |
| — | Edit mode toggle | ✅ Extended | ✅ Extended | Bulk delete bar tagged |
| — | Row → video detail | ✅ Extended | ✅ Extended | Fixture content id |

**Layer battery:** Guest · Completeness · Actions · Extended · Playback · Stress · Monkey — all present both platforms.

**KMP unit:** `DownloadsViewModelTest`, `DownloadsStateTest`.

---

## Home / widgets (HOME-01..05) — ceiling ~95%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| HOME-01 | Main slider | ✅ Completeness | ✅ Completeness | `home_main_slider` |
| HOME-02 | Widget sections + tap | ✅ Completeness + typed `home_widget_section_*` | ✅ Completeness | Item → detail/category/artist when API serves tappable rows |
| HOME-03 | Continue watching | ✅ Item tags | 🔲 dismiss | Row tags on Android |
| HOME-04 | Continue watching full screen | 🔲 | 🔲 | Profile `ContinueWatching` route |
| HOME-05 | Live stream | 🔲 | 🔲 | Player/network dependent |

**Layer battery:** Smoke (`HomeTab`/`HomeWidgets`) · Completeness · Empty (gate) · Stress · Monkey — Android; iOS Completeness + Empty + Feed smoke.

---

## Shell (SMOKE-01/02) — ceiling ~90%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| SMOKE-01 | Launch | ✅ `MainActivityLaunchTest` | ✅ `FilmnetLaunchUITests` | |
| SMOKE-02 | Tab navigation | ✅ Tab + Shell completeness | ✅ `FilmnetShellUITests` | |
| DLNK home | Deep link home | ✅ Deep link + Shell | — | |

---

## Packages (PKG-01) — ceiling ~85%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| PKG-01 | Packages screen | ✅ Completeness (deep link) | ✅ Completeness | Logged-in + office API |
| PKG-02..04 | Gift / billing | 🔲 | 🔲 | Billing sandbox |

---

## Artist detail — ceiling ~85%

| ID | Scenario | Android | iOS | Notes |
|----|----------|---------|-----|-------|
| — | Screen shell | ✅ Completeness | ✅ Completeness | Set `FILMNET_UI_TEST_ARTIST_ID` |

---

## Consolidated known holes (not silent)

These are **out of scope** for the five completed sectors or blocked by environment. They are tracked in TEST_PLAN Parts 16+ or sector ceiling docs.

| Area | Gap | Owner / next sector |
|------|-----|---------------------|
| Billing | VOD-03, PLAY-05, packages checkout | Part 16 Packages |
| Commerce | VOD-06 purchase return, PROF-04 cancel sub | Fixtures + Part 16 |
| Cinema | VOD-07, VOD-13 countdown | Part 16 CinemaOnline |
| Player OS | PiP, VAST, orientation, background audio | Manual / device lab |
| Player iOS | PiP, VAST, orientation on device | Custom transport covers play/pause, seek, sheets in UI tests |
| Video detail | VOD-10 related, VOD-11 tags, VOD-12 age gate | Part 13 extended (future) |
| Search widgets | Widget-type matrix in search feed | Part 10/18 Home widgets |
| Search catalog | Full genre/country permutation | Dynamic API; representative paths covered |
| Auth extended | AUTH-02..10 split tests | Part 11/19 (smoke done) |
| Home teaser peek | PEEK-01..04 long-press | Future suite |
| Cinema | VOD-07 ticket flow | Part 16 |
| Category | CAT-04 pull-to-refresh pixels, header teaser playback | Documented in [CATEGORY_TESTS.md](CATEGORY_TESTS.md) |
| Downloads | Real download manager progress, fixture mp4 decode | Documented in [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md) |

---

## Verification checklist (before declaring a sector “done”)

- [x] Tags on all interactive chrome used by tests
- [x] `*UiTestConfig` + `*UiTestFlow` helpers (Android + iOS)
- [x] Guest · Completeness · Extended · Stress · Monkey suites
- [x] `run-*-ui-tests.sh` runner with office fixtures
- [x] `*_TESTS.md` with honest ceiling table
- [x] TEST_PLAN Part rows marked ✅
- [x] QA scenario IDs mapped (this file)

See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md) for office network fixtures.
