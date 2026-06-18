---
tags:
  - filmnet
  - qa
aliases:
  - "VIDEO DETAIL TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/VIDEO_DETAIL_TESTS.md
source_sha: df3c1ebeb493e315dd728826014baf80a15dbdc109e70409f03af7bb1b0165b4
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Video detail UI tests

Full **video detail sector battery** — completeness, extended edge cases, guest gating, stress, and monkey suites.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Guest | `FilmnetVideoDetailGuestInstrumentedTest` | `FilmnetVideoDetailGuestUITests` | Deep link shell; invalid content; flood |
| Completeness | `FilmnetVideoDetailCompletenessInstrumentedTest` | `FilmnetVideoDetailCompletenessUITests` | VOD-01..05 scenario coverage |
| Extended | `FilmnetVideoDetailExtendedInstrumentedTest` | `FilmnetVideoDetailExtendedUITests` | Slug/no-slug deep links, VOD-08 guest watch → auth |
| Stress | `FilmnetVideoDetailStressInstrumentedTest` | `FilmnetVideoDetailStressUITests` | Deep-link flood, rapid open/close/back |
| Monkey | `FilmnetVideoDetailMonkeyInstrumentedTest` | `FilmnetVideoDetailMonkeyUITests` | Pseudo-random tagged taps ×120 |
| Smoke | `FilmnetVideoContentDetailInstrumentedTest` | — | Deep link opens detail shell |

## Run full battery

```bash
./scripts/run-video-detail-ui-tests.sh
FILMNET_UI_TEST_CONTENT_ID=<uuid> FILMNET_UI_TEST_SERIES_CONTENT_ID=<series-uuid> ./scripts/run-video-detail-ui-tests.sh
FILMNET_RUN_IOS_VIDEO_DETAIL_TESTS=1 ./scripts/run-video-detail-ui-tests.sh
```

Tune stress/monkey intensity:

```bash
export FILMNET_UI_TEST_VIDEO_DETAIL_MONKEY_ITERATIONS=200
export FILMNET_UI_TEST_VIDEO_DETAIL_STRESS_ITERATIONS=50
export FILMNET_UI_TEST_VIDEO_DETAIL_DEEPLINK_FLOOD=40
./scripts/run-video-detail-ui-tests.sh
```

## Office fixtures

See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md). Smoke tests use `00000000-0000-4000-8000-000000000001` (shell only). Real layout/watch/bookmark tests need a valid staging content UUID on office network.

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_CONTENT_ID` | Movie or single-title UUID for VOD-01/04 |
| `FILMNET_UI_TEST_SERIES_CONTENT_ID` | Serial content UUID for VOD-05 episodes |
| `FILMNET_UI_TEST_CONTENT_SLUG` | Optional slug segment (default: `smoke-title`) |

## Test tags

| Tag | Use |
|-----|-----|
| `video_detail_screen` | Detail root |
| `video_detail_loading` | Shimmer / initial load |
| `video_detail_error` / `video_detail_retry` | Error panel + retry |
| `video_detail_back` | Toolbar back (Android) |
| `video_detail_watch_button` | Primary watch CTA |
| `video_detail_bookmark` | Bookmark toggle |
| `video_detail_episodes_section` | Series episodes block |
| `video_detail_season_selector` | Season picker (multi-season) |
| `video_detail_episode_item_{id}` | Episode carousel tile |

## Honest coverage ceiling (~95%)

| Gap | Why not automated |
|-----|-------------------|
| VOD-02 player launch + resume dialog | Covered by player sector (Parts 14/22); Android auto-seeks, iOS resume needs progress fixture |
| VOD-03 packages/checkout from watch CTA | Billing sandbox + Play/StoreKit |
| VOD-06 purchase return ref | Needs deterministic `purchaseReferenceId` fixture |
| VOD-07 cinema ticket flow | Cinema sector (Part 16/21) |
| VOD-09 next-episode autoplay | Player + series end-state fixture |
| Bookmark state sync with profile | Needs bookmark list fixture (PROF-02 gap) |
| iOS back button | Uses system nav bar back (no custom tag) |

Automatable gaps above are **documented skips**, not silent holes.
