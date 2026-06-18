---
tags:
  - filmnet
  - qa
aliases:
  - "SEARCH TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/SEARCH_TESTS.md
source_sha: 3e6e3c178fabf549875f6159b19d748331642f9fd4e2c3cefef43c3c5e69b47a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Search UI tests

Full **search sector battery** — completeness, filter sheet, empty/error states, pagination, guest access, stress, and monkey suites. Targets **SRCH-01..08** from QA scenarios.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Smoke | `FilmnetSearchInstrumentedTest` | `FilmnetSearchUITests` | Field + filter + type query |
| Guest | `FilmnetSearchGuestInstrumentedTest` | `FilmnetSearchGuestUITests` | Guest can search without auth |
| Completeness | `FilmnetSearchCompletenessInstrumentedTest` | `FilmnetSearchCompletenessUITests` | SRCH-01 query, empty prompt, results |
| Filter | `FilmnetSearchFilterInstrumentedTest` | `FilmnetSearchFilterUITests` | SRCH-03 + SRCH-07 filter apply/clear/dismiss/catalog + tab persistence |
| Extended | `FilmnetSearchExtendedInstrumentedTest` | `FilmnetSearchExtendedUITests` | SRCH-02/04/06/08 clear, detail nav, query persistence, Persian input |
| Empty/Error | `FilmnetSearchEmptyStateInstrumentedTest` | `FilmnetSearchEmptyUITests` | SRCH-05 placeholder, no-results, offline hook, real network drop + retry |
| Pagination | `FilmnetSearchPaginationInstrumentedTest` | `FilmnetSearchPaginationUITests` | Scroll → load-more sentinel |
| Stress | `FilmnetSearchStressInstrumentedTest` | `FilmnetSearchStressUITests` | Rapid query + filter loops |
| Monkey | `FilmnetSearchMonkeyInstrumentedTest` | `FilmnetSearchMonkeyUITests` | Tagged search chrome taps ×120 |

## Run full battery

```bash
./scripts/run-search-ui-tests.sh
FILMNET_UI_TEST_SEARCH_QUERY=سریال ./scripts/run-search-ui-tests.sh
FILMNET_RUN_IOS_SEARCH_TESTS=1 ./scripts/run-search-ui-tests.sh
```

Tune intensity:

```bash
export FILMNET_UI_TEST_SEARCH_MONKEY_ITERATIONS=200
export FILMNET_UI_TEST_SEARCH_STRESS_ITERATIONS=50
export FILMNET_UI_TEST_SEARCH_RESULTS_TIMEOUT_MS=45000
./scripts/run-search-ui-tests.sh
```

## Office fixtures

Requires **office network** (live staging search API) for result/pagination tests. Offline error uses KMP hook `SearchViewModel.UI_TEST_OFFLINE_QUERY` (`__filmnet_ui_test_offline__`) — no network toggle needed on iOS.

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_SEARCH_QUERY` | Query with hits (default `film`) |
| `FILMNET_UI_TEST_SEARCH_PERSIAN_QUERY` | SRCH-08 Persian query (default `فیلم`) |
| `FILMNET_UI_TEST_SEARCH_NO_RESULTS_QUERY` | Deterministic zero-hit query |
| `FILMNET_UI_TEST_SEARCH_FILTER_TYPE_MOVIE` | Catalog type value (default `movie`) |
| `FILMNET_UI_TEST_SEARCH_DEBOUNCE_MS` | Debounce wait buffer (default 300 + 250ms) |
| `FILMNET_UI_TEST_SEARCH_RESULTS_TIMEOUT_MS` | API result wait (default 30000) |
| `FILMNET_UI_TEST_SEARCH_PAGINATION_TIMEOUT_MS` | Load-more wait (default 45000) |

## Test tags

| Tag | Use |
|-----|-----|
| `search_screen` | Search tab root |
| `search_query_field` | Query input |
| `search_filter_button` | Open filter sheet |
| `search_clear_query` | Clear (×) control |
| `search_filter_active_badge` | Accent dot when filters applied |
| `search_results_list` | Results LazyColumn / ScrollView |
| `search_loading` | Initial skeleton |
| `search_empty_prompt` | Pre-search / &lt;2 chars |
| `search_no_results` | Zero hits |
| `search_error` / `search_retry` | Error state + retry |
| `search_loading_more` | Pagination footer |
| `search_filter_sheet` | Filter modal |
| `search_filter_apply` / `search_filter_clear` / `search_filter_dismiss` | Sheet actions |
| `search_filter_dubbed` / `search_filter_subtitle` | Feature toggles |
| `search_filter_option_<value>` | Catalog multi-select rows |
| `search_filter_order_<value>` | Sort order rows |
| `search_video_item_<contentId>` | Video result row tap target |

## Honest coverage ceiling (~97%)

| Gap | Why not automated |
|-----|-------------------|
| Search widget carousel matrix | Widget-type coverage lives in Part 10/18 (home widgets); search feed reuses `home_widget_section` |
| Full genre/country catalog permutation | Dynamic staging catalog; tests cover type/subtitle/order + dubbed representative paths |
| iOS real airplane-mode toggle | No public XCUITest API; SRCH-05 covered via KMP offline hook + Android `svc wifi/data` drop |
| SRCH-08 cursor/RTL layout pixels | Input + results asserted; typographic RTL cursor position is visual QA |

Automatable gaps above are **documented skips**, not silent holes.

See [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) for cross-sector QA ID map and consolidated hole registry.
