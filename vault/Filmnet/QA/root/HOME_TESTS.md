---
tags:
  - filmnet
  - qa
aliases:
  - "HOME TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/HOME_TESTS.md
source_sha: 1a5d9bcb1fdd0f0b2101b2d1e14806a18b6b280fe259f53919e2a04ad3d03c1a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Home & widgets UI tests

Battery for **HOME-01..05** and **SMOKE-03** — main slider, widget sections, tap → destination, error/retry, stress/monkey.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Tags | `FilmnetHomeTagsInstrumentedTest` | — | FS-2060: feed, sections, slider, items, error/retry |
| Smoke | `HomeTabInstrumentedTest` | `FilmnetHomeFeedUITests` | Feed list after launch |
| Smoke | `HomeWidgetsInstrumentedTest` | — | Typed widget sections in feed |
| Completeness | `FilmnetHomeCompletenessInstrumentedTest` | `FilmnetHomeCompletenessUITests` | Slider, sections, item tap → detail |
| Empty/Error | `FilmnetHomeEmptyStateInstrumentedTest` | `FilmnetHomeEmptyUITests` | `UiTestHomeGate` force error + retry |
| Stress | `FilmnetHomeStressInstrumentedTest` | `FilmnetHomeStressUITests` | One lap Search → Categories → Home per iteration + scroll |
| Monkey | `FilmnetHomeMonkeyInstrumentedTest` | — | Home feed scroll stress (stays on Home; default 36 iters) |

## Run

```bash
./scripts/run-home-ui-tests.sh
FILMNET_RUN_IOS_HOME_TESTS=1 ./scripts/run-home-ui-tests.sh
```

Force-error empty test: `run-home-ui-tests.sh` sets `FILMNET_UI_TEST_HOME_FORCE_ERROR=1` automatically for `FilmnetHomeEmptyStateInstrumentedTest` only (via `UiTestRunnerArgs` in `FilmnetApplication`).

## Tags

| Tag | Use |
|-----|-----|
| `home_feed_list` | Feed `LazyColumn` / `ScrollView` |
| `home_widget_section_<type>` | Per-widget-type section (`main_slider`, `regular_carousel`, …) |
| `home_widget_item_<id>` | Carousel / slider / continue-watching tap targets |
| `home_main_slider` | Main slider pager |
| `home_loading` / `home_error` / `home_retry` / `home_empty` | Load and error chrome |
| `home_load_more_error` / `home_load_more_retry` | Pagination failure row |
| `home_profile_avatar` / `home_login_register` | Top bar chrome |

## Honest ceiling (~95%)

| Gap | Why not automated |
|-----|-------------------|
| Per-widget-type dedicated files (TEST_PLAN Part 10 list) | Covered by typed section tags + completeness tap |
| Auto-scroll timing (HOME-01) | Flaky on CI; slider visibility asserted |
| Teaser peek (PEEK-01..04) | Long-press gesture; separate future suite |
| Pull-to-refresh pixels | Retry + reload paths covered via error gate |
| Live stream player entry | Device/network dependent |

See [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md).
