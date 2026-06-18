---
tags:
  - filmnet
  - qa
aliases:
  - "CATEGORY TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/CATEGORY_TESTS.md
source_sha: 2bcf7ec1f5bd5ae5af7f3d6048964b1ead82b9ea837822c9bd10336b0ef454e4
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Category UI tests

Full **category sector battery** — categories tab grid, type segments, category detail listing, pagination, guest access, empty/error states, stress, and monkey suites. Targets **CAT-01..05** from QA scenarios.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Guest | `FilmnetCategoryGuestInstrumentedTest` | `FilmnetCategoryGuestUITests` | Guest can browse tab + detail |
| Tab completeness | `FilmnetCategoriesCompletenessInstrumentedTest` | `FilmnetCategoriesCompletenessUITests` | CAT-01 grid, CAT-02 segments |
| Detail completeness | `FilmnetCategoryDetailCompletenessInstrumentedTest` | `FilmnetCategoryDetailCompletenessUITests` | CAT-03 listing load |
| Extended | `FilmnetCategoryDetailExtendedInstrumentedTest` | `FilmnetCategoryDetailExtendedUITests` | CAT-03 video → detail, back, tab isolation |
| Empty/Error | `FilmnetCategoryDetailEmptyStateInstrumentedTest` | `FilmnetCategoryDetailEmptyUITests` | CAT-05 offline hook, retry, Android tab network drop |
| Pagination | `FilmnetCategoryDetailPaginationInstrumentedTest` | `FilmnetCategoryDetailPaginationUITests` | Scroll → load-more sentinel |
| Stress | `FilmnetCategoryStressInstrumentedTest` | `FilmnetCategoryStressUITests` | Rapid open/close + segment toggles |
| Monkey | `FilmnetCategoryMonkeyInstrumentedTest` | `FilmnetCategoryMonkeyUITests` | Tagged category chrome taps ×120 |

## Run full battery

```bash
./scripts/run-category-ui-tests.sh
FILMNET_UI_TEST_CATEGORY_ID=9F36B765-9219-41CC-9D6B-FA56B22CD9BE ./scripts/run-category-ui-tests.sh
FILMNET_RUN_IOS_CATEGORY_TESTS=1 ./scripts/run-category-ui-tests.sh
```

## Office fixtures

Requires **office network** (live staging categories API) for grid/detail/pagination tests. Offline error uses KMP hook `CategoryDetailViewModel.UI_TEST_OFFLINE_CATEGORY_ID` (`__filmnet_ui_test_offline_category__`).

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_CATEGORY_ID` | Category with videos (default kids/teen staging UUID) |
| `FILMNET_UI_TEST_CATEGORY_LOAD_TIMEOUT_MS` | Detail/grid load wait (default 45000) |
| `FILMNET_UI_TEST_CATEGORY_PAGINATION_TIMEOUT_MS` | Load-more wait (default 45000) |
| `FILMNET_UI_TEST_OPEN_CATEGORY_ID` | iOS launch env — auto-open detail on Categories tab (offline tests) |

## KMP unit tests

| Module | File | Coverage |
|--------|------|----------|
| `features:category` | `CategoryViewModelTest` | Tab load, segments, refresh, router |
| `features:categoryDetail` | `CategoryDetailViewModelTest` | Load, offline hook, retry, pagination, router |
| `features:categoryDetail` | `CategoryDetailStateTest` | `canLoadMore`, `shouldPrefetchAt` |
| `features:categoryDetail` | `FetchCategoryDetailUseCaseTest` | Live vs non-live enrichment |
| `features:categoryDetail` | `LoadMoreCategoryDetailUseCaseTest` | Next-page URL validation |

## Test tags

| Tag | Use |
|-----|-----|
| `categories_screen` | Categories tab root |
| `categories_grid` | Category grid |
| `categories_loading` | Tab skeleton |
| `categories_error` / `categories_retry` | Tab error state |
| `categories_empty` | Tab empty state |
| `categories_type_<TYPE>` | Segment control (DEFAULT/GENRE/TERRITORY) |
| `category_card_<categoryId>` | Grid tile tap target |
| `category_detail_screen` | Detail root |
| `category_detail_loading` | Detail shimmer |
| `category_detail_title` | Category title |
| `category_detail_grid` | Video grid |
| `category_detail_video_item_<contentId>` | Grid cell → video detail |
| `category_detail_loading_more` | Pagination footer |
| `category_detail_error` / `category_detail_retry` | Error panel |
| `category_detail_back` | Back control (Android) |
| `category_detail_empty` | Empty listing |

## Honest coverage ceiling (~99%)

| Gap | Why not automated |
|-----|-------------------|
| CAT-04 pull-to-refresh gesture | Compose/SwiftUI refresh not exposed to XCUITest/Compose test semantics; reload covered indirectly via retry + tab re-open |
| Header teaser mute / live stream widget matrix | Live category VOD widget paths partially covered by `FetchCategoryDetailUseCaseTest`; full teaser playback is device lab |
| iOS categories tab real airplane mode | No public XCUITest API; CAT-05 tab error uses Android `svc wifi/data` drop |
| Empty API category list on staging | Rare on office network; empty detail state tagged but not fixture-driven |

Automatable gaps above are **documented skips**, not silent holes.

See [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md) for cross-sector QA ID map.
