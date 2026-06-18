---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "TEST SECTORS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/TEST_SECTORS.md
source_sha: c5409add518912747b500ccf7c41fa9ff88fb28e4f3ee97dcb3b10c478aae969
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet mobile — test sectors

**Audience:** Developers, QA, CI  
**Last updated:** 2026-06-07

The app is split into **sectors** — one product area per sector. Each sector owns **KMP unit tests** and an optional **UI battery** (Android instrumented + iOS XCUITest) with the same layer names everywhere.

| Doc | Role |
|-----|------|
| **This file** | Sector catalog, modules, scripts, status |
| [TEST_PLAN.md](TEST_PLAN.md) | Per-file checklist + legacy Part numbers |
| [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) | QA scenario ID → suite mapping |
| [QA_UI_TEST_SCENARIOS.md](QA_UI_TEST_SCENARIOS.md) | Manual + automation steps |
| [JIRA_TEST_SECTORS_BACKLOG.md](JIRA_TEST_SECTORS_BACKLOG.md) | Jira Tasks/Sub-tasks (Epic FS-2088) |

---

## Sector map (product areas)

```mermaid
flowchart TB
  subgraph shell [S01 Shell]
    Launch[Launch / splash]
    Tabs[Tab bar / rail]
    DL[Deep links]
  end
  subgraph tabs [Main tabs]
    Home[S03 Home]
    Search[S04 Search]
    Cat[S05 Category]
    DL2[S10 Downloads]
  end
  subgraph auth [S02 Auth]
    Login[Phone / OTP / password]
    ProfSel[Profile selection]
  end
  shell --> tabs
  auth --> tabs
  Home --> VOD[S06 Video detail]
  VOD --> Play[S07 Player]
  Home --> Artist[S11 Artist]
  Cat --> VOD
  Search --> VOD
  Prof[S08 Profile] --> VOD
  Prof --> Pkg[S09 Packages]
  VOD --> Cinema[S12 Cinema]
  Geo[S13 International] -.-> Home
  TabT[S14 Tablet] -.-> shell
  TabT -.-> Home
```

| ID | Sector | User-facing scope | KMP / features | UI battery doc | Run script |
|----|--------|-------------------|----------------|----------------|------------|
| **S01** | **Shell** | Launch, tab bar, deep links to home/profile/packages/downloads | `core/models` (deeplink), app shell | [SHELL_TESTS.md](SHELL_TESTS.md) | `./scripts/run-shell-ui-tests.sh` |
| **S02** | **Auth** | Phone, OTP, password, profiles, PIN, sessions | `core/auth`, `core/validation` | [AUTH_TESTS.md](AUTH_TESTS.md) | `./scripts/run-auth-ui-tests.sh` |
| **S03** | **Home** | Feed, widgets, main slider, continue watching on home | `features/home`, widget VMs | [HOME_TESTS.md](HOME_TESTS.md) | `./scripts/run-home-ui-tests.sh` |
| **S04** | **Search** | Query, filters, results, pagination | `features/search` | [SEARCH_TESTS.md](SEARCH_TESTS.md) | `./scripts/run-search-ui-tests.sh` |
| **S05** | **Category** | Category grid, type segments, category detail listing | `features/category` | [CATEGORY_TESTS.md](CATEGORY_TESTS.md) | `./scripts/run-category-ui-tests.sh` |
| **S06** | **Video detail** | Title page, episodes, bookmark, watch CTA | `features/videoContentDetail` | [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md) | `FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-video-detail-ui-tests.sh` |
| **S07** | **Player** | Playback, controls, quality, speed, lock | `features/player` ( + detail bridge) | [PLAYER_TESTS.md](PLAYER_TESTS.md) | `FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh` |
| **S08** | **Profile** | Hub, bookmarks, history, wallet, settings, profile switch | `core/auth` (profile VMs), profile routes | [PROFILE_TESTS.md](PROFILE_TESTS.md) | `./scripts/run-profile-ui-tests.sh` |
| **S09** | **Packages** | Plans, gift code, checkout entry | `features/commerce` | [PACKAGES_TESTS.md](PACKAGES_TESTS.md) | `./scripts/run-packages-ui-tests.sh` |
| **S10** | **Downloads** | Offline list, pause/resume, play downloaded | `features/downloads` | [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md) | `./scripts/run-downloads-ui-tests.sh` |
| **S11** | **Artist** | Person / artist detail | `features` + listing APIs | [ARTIST_TESTS.md](ARTIST_TESTS.md) | `FILMNET_UI_TEST_ARTIST_ID=<id> ./scripts/run-artist-ui-tests.sh` |
| **S12** | **Cinema online** | Ticket sessions, seat picker, purchase countdown | `features/videoContentDetail` (cinema) | [CINEMA_TESTS.md](CINEMA_TESTS.md) | `FILMNET_UI_TEST_CINEMA_CONTENT_ID=<id> ./scripts/run-cinema-ui-tests.sh` |
| **S13** | **International preview** | Geo gate, region picker, TMDB catalog home/detail | `features/tmdbCatalog`, `core/shared` geo | [INTERNATIONAL_TESTS.md](INTERNATIONAL_TESTS.md) | 🔲 no runner yet |
| **S14** | **Tablet layout** | Navigation rail, expanded home, orientation policy | `designSystem/sizing` | [TABLET_TESTS.md](TABLET_TESTS.md) | `./scripts/run-tablet-ui-tests.sh` |
| **S15** | **Cross-cutting** | Localization, design tokens, deeplinks, global stress | `core/localization`, `designSystem/*`, `core/models` | — | `./gradlew preCommitVerification` |

**iOS:** set `FILMNET_RUN_IOS_<SECTOR>_TESTS=1` on the matching script (see each `*_TESTS.md`).

**All Android batteries:** `./scripts/run-all-ui-tests.sh` (skips video/player without `FILMNET_UI_TEST_CONTENT_ID`).

---

## Standard UI battery layers

When adding or extending a sector, use these **layers** in order. Not every sector needs every layer.

| Layer | Purpose | Typical classes |
|-------|---------|-----------------|
| **Tags** | Semantics / testTag audit | `*TagsInstrumentedTest` |
| **Smoke** | One happy path after launch | `*Launch*`, `HomeTab*`, guest entry |
| **Completeness** | QA scenario IDs for the sector | `Filmnet*Completeness*` |
| **Extended** | Deep links, stack isolation, extra flows | `Filmnet*Extended*` |
| **Depth** | Sub-screen actions (remove row, PIN) | `Filmnet*Depth*` (profile) |
| **Filter / Actions** | Sector-specific (search filters, download pause) | `*Filter*`, `*Actions*` |
| **Empty** | Error gate + retry | `*EmptyState*` + `UiTest*Gate` in KMP |
| **Pagination** | Load-more | `*Pagination*` |
| **Guest** | Logged-out / cleared app | `*Guest*` |
| **Stress** | Rapid navigation loops | `*Stress*` |
| **Monkey** | Random tagged taps ×N | `*Monkey*` |

**Sector done (UI)** when: tags documented, `run-*-ui-tests.sh` exists, `*_TESTS.md` has an honest ceiling table, and [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) maps QA IDs.

---

## Per-sector status

Status: **✅ Battery shipped** · **🚧 Partial** · **🔲 Not started**

### S01 — Shell ✅

| Layer | Android | iOS |
|-------|---------|-----|
| Smoke | `MainActivityLaunchTest` | `FilmnetLaunchUITests` |
| Navigation | `FilmnetTabNavigationInstrumentedTest` | `FilmnetShellUITests` |
| Deep link | `FilmnetDeepLinkInstrumentedTest` | — |
| Completeness | `FilmnetShellCompletenessInstrumentedTest` | `FilmnetShellUITests` |

**Unit:** `AppDeepLinkParserTest` ✅ · route serialization 🔲  
**Gaps:** splash, force-update, bottom-nav re-tap scroll (TEST_PLAN Part 9)

---

### S02 — Auth 🚧

| Layer | Android | iOS |
|-------|---------|-----|
| Guest smoke | `FilmnetGuestAuthInstrumentedTest` | `FilmnetGuestAuthUITests` |
| Phone entry | `FilmnetAuthFlowInstrumentedTest` | `FilmnetAuthFlowUITests` |
| OTP | `FilmnetAuthOtpInstrumentedTest` | `FilmnetAuthOtpUITests` |
| Password | `FilmnetAuthPasswordInstrumentedTest` | `FilmnetAuthPasswordUITests` |
| Session limit | `FilmnetAuthSessionManagementInstrumentedTest` | `FilmnetAuthSessionManagementUITests` |
| Profile selection | `FilmnetAuthProfileSelectionInstrumentedTest` | `FilmnetAuthProfileSelectionUITests` |

**Unit:** [AUTH_TESTS.md](AUTH_TESTS.md) — `PINValidatorTest`, `ChangePasswordViewModelTest`, `AuthViewModelTest`, `PhoneNumberValidatorTest`, `OtpTtlParserTest`, `AuthViewModelSessionManagementTest`, `AuthViewModelProfileSelectionTest` ✅  
**Gaps:** extended OTP/password scenarios (resend timer, wrong OTP, show/hide) — see TEST_PLAN Part 11/19 🚧

---

### S03 — Home ✅

| Layer | Android | iOS |
|-------|---------|-----|
| Smoke | `HomeTabInstrumentedTest`, `HomeWidgetsInstrumentedTest` | `FilmnetHomeFeedUITests` |
| Completeness | `FilmnetHomeCompletenessInstrumentedTest` | `FilmnetHomeCompletenessUITests` |
| Empty / Stress / Monkey | ✅ | Empty ✅ · Stress ✅ |

**Unit:** `HomeWidgetLayoutTest`, `WidgetTeaserPeekCoordinatorTest` ✅  
**Gaps:** teaser peek (PEEK-01..04), live stream entry, HOME-04 full screen

---

### S04 — Search ✅

Full battery — see [SEARCH_TESTS.md](SEARCH_TESTS.md).  
**Unit:** `SearchFiltersTest` ✅

---

### S05 — Category ✅

Full battery — see [CATEGORY_TESTS.md](CATEGORY_TESTS.md).  
**Unit:** `CategoryViewModelTest`, `CategoryDetailViewModelTest`, … ✅

---

### S06 — Video detail ✅

Full battery — see [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md). Requires `FILMNET_UI_TEST_CONTENT_ID`.  
**Unit:** `VideoContentDetailViewModelTest`, `WatchButtonSectionLogicTest`, … 🚧 (episodes VM 🔲)

---

### S07 — Player 🚧

Full battery — see [PLAYER_TESTS.md](PLAYER_TESTS.md). Requires `FILMNET_UI_TEST_CONTENT_ID`.  
**Shipped:** completeness, extended, stress, monkey, guest suites (Android + iOS).  
**In progress ([FS-2130](https://issues.scratnet.com/browse/FS-2130)):** PiP/orientation device-lab tests PLAY-06/11/12, VAST PLAY-10, resume fixture VOD-02.

---

### S08 — Profile ✅

Full battery — see [PROFILE_TESTS.md](PROFILE_TESTS.md). Office network + optional `FILMNET_UI_TEST_PROFILE_PIN`.  
**Unit:** `ProfileDetailViewModelTest`, `AuthViewModelProfileManagementTest`, … ✅

---

### S09 — Packages 🚧

| Layer | Android | iOS |
|-------|---------|-----|
| Completeness | `FilmnetPackagesCompletenessInstrumentedTest` | `FilmnetPackagesCompletenessUITests` |

**Unit:** `CommerceProfileViewModelTest` ✅ · `PackagesViewModelTest` 🔲  
**Gaps:** gift code, Play Billing / StoreKit (PKG-02..04)

---

### S10 — Downloads ✅

Full battery — see [DOWNLOADS_TESTS.md](DOWNLOADS_TESTS.md).  
**Unit:** `DownloadsViewModelTest` ✅

---

### S11 — Artist ✅

| Layer | Android | iOS |
|-------|---------|-----|
| Completeness | `FilmnetArtistDetailCompletenessInstrumentedTest` | `FilmnetArtistCompletenessUITests` |
| Stress / monkey | `FilmnetArtistStressInstrumentedTest`, `FilmnetArtistMonkeyInstrumentedTest` | `FilmnetArtistStressUITests`, `FilmnetArtistMonkeyUITests` |
| Empty filmography | `FilmnetArtistEmptyFilmographyInstrumentedTest` (optional id) | `FilmnetArtistEmptyFilmographyUITests` |

Requires `FILMNET_UI_TEST_ARTIST_ID`; optional `FILMNET_UI_TEST_ARTIST_EMPTY_ID` for empty suite.

---

### S12 — Cinema online 🚧

**Unit:** `CinemaOnlineTicketViewModelTest`, `CinemaOnlineTicketFormattingTest`, discount/purchase helpers ✅  
**UI:** shell + monkey — see [CINEMA_TESTS.md](CINEMA_TESTS.md) (VOD-07). **Gaps:** seat map, purchase sandbox, countdown expiry.

---

### S13 — International preview 🔲

**Product:** [INTERNATIONAL_PREVIEW_MODE.md](../product/INTERNATIONAL_PREVIEW_MODE.md)  
**Code:** `features/tmdbCatalog`, `core/shared` geo access  
**Tests:** 🔲 — see [INTERNATIONAL_TESTS.md](INTERNATIONAL_TESTS.md)

---

### S14 — Tablet layout ✅

| Layer | Android | iOS |
|-------|---------|-----|
| TABLET-01 | `FilmnetTabletLayoutInstrumentedTest` | `FilmnetTabletLayoutUITests` |
| TABLET-02 | `FilmnetTabletOrientationInstrumentedTest` | — (policy differs; manual iPad rotation QA) |

**Unit:** `TabletPresentationPolicyTest`, `AppShellPolicyTest` ✅ · Runner: `./scripts/run-tablet-ui-tests.sh`

---

### S15 — Cross-cutting 🚧

| Area | Location | Status |
|------|----------|--------|
| Deeplinks | `core/models/.../AppDeepLinkParserTest` | ✅ |
| Widget / filter | `WidgetTeaserPeekCoordinatorTest`, `FilterDraftTest` | ✅ |
| Localization completeness | — | 🔲 |
| Design token exhaustiveness | — | 🔲 |
| Global monkey / network drop | TEST_PLAN Part 24 | 🔲 |

Runs in CI via `./gradlew preCommitVerification` and `ios-verification.yml`.

---

## KMP unit tests by sector

| Sector | `commonTest` location (primary) |
|--------|----------------------------------|
| S02 Auth | `core/auth/src/commonTest/` |
| S08 Profile | `core/auth/` (profile VMs) |
| S09 Packages | `features/commerce/src/commonTest/` |
| S06 Video detail | `features/videoContentDetail/src/commonTest/` |
| S12 Cinema | same module (cinema ticket) |
| S05 Category | `features/category/src/commonTest/` |
| S10 Downloads | `features/downloads/src/commonTest/` |
| S03 Home / widgets | `designSystem/sizing/`, home feature tests |
| S15 Cross-cutting | `core/localization/`, `core/models/`, `designSystem/*/` |

---

## Legacy TEST_PLAN “Parts” → sectors

| Old Part | Sector |
|----------|--------|
| 1 | S02 Auth (unit) |
| 2 | S08 Profile (unit) |
| 3 | S09 Packages (unit) |
| 4 | S06 Video detail (unit) |
| 5 | S12 Cinema (unit) |
| 6 | S15 Cross-cutting (navigation) |
| 7 | S15 Cross-cutting (localization / design) |
| 8 | S03 Home (unit widgets) |
| 9 | S01 Shell + S14 Tablet (UI) |
| 10 | S03 Home (UI) |
| 11 | S02 Auth (UI) |
| 12 | S08 Profile (UI) |
| 13 | S06 Video detail (UI) |
| 14 | S07 Player (UI) |
| 15 | S04 Search (UI) |
| 16 | S05 Category, S10 Downloads, S09 Packages, S11 Artist, S12 Cinema (UI) |
| 17–18 | S01 Shell, S03 Home (iOS UI) |
| 19 | S02 Auth (iOS UI) |
| 20 | S08 Profile (iOS UI) |
| 21 | S06 Video detail (iOS UI) |
| 22 | S07 Player (iOS UI) |
| 23 | S04–S11 remaining (iOS UI) |
| 24 | S15 Cross-cutting (stress / monkey) |

---

## Adding a new sector

1. Pick **ID** (`S16`) and name; add a row to the sector map above.
2. Create `docs/testing/<SECTOR>_TESTS.md` (suites, tags, ceiling, env vars).
3. Add `scripts/run-<sector>-ui-tests.sh` listing Android classes + iOS suites.
4. Wire into `run-all-ui-tests.sh` if it should run in the full battery.
5. Add KMP `UiTest*Gate` fixtures if you need deterministic error/empty states.
6. Map QA IDs in [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md).
7. Update checklist rows in [TEST_PLAN.md](TEST_PLAN.md) under the matching Part or sector section.

---

## Run everything

```bash
# Android — all sectors with runners (set content id for VOD + player)
export FILMNET_UI_TEST_CONTENT_ID=<office-uuid>
./scripts/run-all-ui-tests.sh

# Single sector examples
./scripts/run-auth-ui-tests.sh
FILMNET_RUN_IOS_HOME_TESTS=1 ./scripts/run-home-ui-tests.sh

# KMP unit (all modules)
./gradlew allTests

# Preflight sector harness
./scripts/verify-test-sectors.sh
```

See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md) for office network fixtures.
