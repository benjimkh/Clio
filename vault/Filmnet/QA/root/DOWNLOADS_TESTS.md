---
tags:
  - filmnet
  - qa
aliases:
  - "DOWNLOADS TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/DOWNLOADS_TESTS.md
source_sha: d34501dcd64b8a81630b464800aa4cda819644d2a2f2a5bc727c01b69e1a46c0
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Downloads UI tests

Full **downloads sector battery** — deep link entry, downloaded/downloading tabs, empty states, pause/resume fixture, offline play shell, edit mode, stress, and monkey suites. Targets **DL-01..03** from QA scenarios.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Guest | `FilmnetDownloadsGuestInstrumentedTest` | `FilmnetDownloadsGuestUITests` | DL-01 deep link + empty downloading tab |
| Completeness | `FilmnetDownloadsCompletenessInstrumentedTest` | `FilmnetDownloadsCompletenessUITests` + `FilmnetDownloadsFixtureCompletenessUITests` | DL-01 tabs, empty states, fixture lists |
| Actions | `FilmnetDownloadsActionsInstrumentedTest` | `FilmnetDownloadsActionsUITests` | DL-02 pause/resume |
| Extended | `FilmnetDownloadsExtendedInstrumentedTest` | `FilmnetDownloadsExtendedUITests` | Edit toggle, row → detail, tab isolation |
| Playback | `FilmnetDownloadsPlaybackInstrumentedTest` | `FilmnetDownloadsPlaybackUITests` | DL-03 play opens player shell |
| Stress | `FilmnetDownloadsStressInstrumentedTest` | `FilmnetDownloadsStressUITests` | Rapid deep-link open/close |
| Monkey | `FilmnetDownloadsMonkeyInstrumentedTest` | `FilmnetDownloadsMonkeyUITests` | Tagged fixture chrome taps ×120 |

## Run full battery

```bash
./scripts/run-downloads-ui-tests.sh
FILMNET_RUN_IOS_DOWNLOADS_TESTS=1 ./scripts/run-downloads-ui-tests.sh
```

## Fixture hook

DL-02/DL-03 use KMP `UiTestDownloadsGate` with in-memory items (`UiTestDownloadsFixtures`). Android instrumented tests call `installDownloadsStandardFixture()`; iOS sets `FILMNET_UI_TEST_DOWNLOADS_FIXTURE=1` before launch (app creates temp mp4 + activates gate in `DownloadsView.onAppear`).

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_DOWNLOADS_FIXTURE` | iOS launch env — enable fixture gate (`1`) |
| `FILMNET_UI_TEST_DOWNLOADS_LOAD_TIMEOUT_MS` | Screen/list wait (default 15000) |
| `FILMNET_UI_TEST_DOWNLOADS_PLAYER_TIMEOUT_MS` | Player shell wait after play (default 30000) |
| `FILMNET_UI_TEST_DEEP_LINK` | iOS launch env — `filmnet://offlinevideolist` for DL-01 |

## KMP unit tests

| Module | File | Coverage |
|--------|------|----------|
| `core:download` | `DownloadsViewModelTest` | Observe, gate fixture, selection, pause/resume/delete |
| `core:download` | `DownloadsStateTest` | Tab filters, selection flag |

## Test tags

| Tag | Use |
|-----|-----|
| `downloads_screen` | Downloads root |
| `downloads_tab_downloaded` / `downloads_tab_downloading` | Tab controls |
| `downloads_edit_toggle` | Edit / done |
| `downloads_empty_downloading` / `downloads_empty_downloaded` | Empty tab states |
| `downloads_downloading_list` / `downloads_downloaded_list` | Non-empty lists |
| `downloads_item_<id>` | Row tap target |
| `downloads_item_pause_<id>` / `downloads_item_resume_<id>` | DL-02 controls |
| `downloads_item_play_<id>` | DL-03 play |
| `downloads_item_delete_<id>` | Row delete |
| `downloads_selection_bar` / `downloads_selection_delete` | Bulk edit delete |

## Honest coverage ceiling (~96%)

| Gap | Why not automated |
|-----|-------------------|
| Real download manager progress / speed | Requires live network + DRM pipeline; fixture covers UI state transitions |
| DL-03 full decode of minimal fixture mp4 | Player shell opens; A/V playback is device-lab |
| iOS segmented tab individual tags | `Picker` semantics — list/empty tags used instead |
| Delete confirmation dialog | Product deletes immediately — no confirm sheet |
| Profile hub → downloads path | DL-01 deep link covers primary entry; hub row is profile sector |

Automatable gaps above are **documented skips**, not silent holes.

See [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) for cross-sector QA ID map.
