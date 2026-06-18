---
tags:
  - filmnet
  - qa
aliases:
  - "PROFILE TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PROFILE_TESTS.md
source_sha: 08a780abbbb6668b25cf421f853b345a0f33e689a4d402fcc392695f7c82d509
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Profile hub UI tests

Full **profile sector battery** — completeness, extended edge cases, guest gating, stress, and monkey suites.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Guest | `FilmnetProfileGuestInstrumentedTest` | `FilmnetProfileGuestUITests` | No avatar/hub; deep-link flood; login → auth |
| Completeness | `FilmnetProfileCompletenessInstrumentedTest` | `FilmnetProfileCompletenessUITests` | PROF-01..11 scenario coverage |
| Depth | `FilmnetProfileDepthInstrumentedTest` | `FilmnetProfileDepthUITests` | PROF-02 remove bookmark, PROF-03 history → detail, PROF-09 PIN |
| Extended | `FilmnetProfileExtendedInstrumentedTest` | `FilmnetProfileExtendedUITests` | Dismiss, logout cancel, double-tap, deep links, profile switch |
| Stress | `FilmnetProfileStressInstrumentedTest` | `FilmnetProfileStressUITests` | Rapid open/close, hub row loops, deep-link flood |
| Monkey | `FilmnetProfileMonkeyInstrumentedTest` | `FilmnetProfileMonkeyUITests` | Pseudo-random tagged taps + back (120+ iterations) |
| Smoke | `ProfileHubInstrumentedTest`, `FilmnetProfileFlowInstrumentedTest` | `FilmnetProfileHubUITests`, `FilmnetProfileFlowUITests` | Pre-logged-in sanity |

**iOS parity:** Active subscriptions, wallet, and purchased videos hub rows match Android (`ProfileView`).

## Run full battery

```bash
./scripts/run-profile-ui-tests.sh
FILMNET_RUN_IOS_PROFILE_TESTS=1 ./scripts/run-profile-ui-tests.sh
```

Tune stress/monkey intensity:

```bash
export FILMNET_UI_TEST_PROFILE_MONKEY_ITERATIONS=200
export FILMNET_UI_TEST_PROFILE_STRESS_ITERATIONS=50
export FILMNET_UI_TEST_PROFILE_DEEPLINK_FLOOD=40
./scripts/run-profile-ui-tests.sh
```

## Office fixtures

See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md). Profile switch (PROF-09) needs multi-profile account + optional `FILMNET_UI_TEST_PROFILE_PIN` for locked profiles.

## Test tags

| Tag | Use |
|-----|-----|
| `profile_hub_*` | Hub menu rows |
| `profile_*_screen` | Sub-screen roots |
| `profile_hub_dismiss` | Close hub (Android) |
| `profile_hub_account_card` | Account summary card |
| `filmnet_alert_*` | Logout / confirm dialogs |
| `profile_bookmark_item_*` / `profile_bookmark_remove_*` | Bookmark row + remove (depth) |
| `profile_watch_history_item_*` | Watch history row tap → detail (depth) |
| `auth_profile_item_*` | Profile grid cards |
| `auth_profile_pin_*` | PIN entry when switching |

## Honest coverage ceiling (~98%)

| Gap | Why not automated |
|-----|-------------------|
| PROF-04 cancel subscription | Destructive; backend state dependent |
| Real `adb monkey` | Use `./scripts/run-profile-ui-tests.sh` semantic monkey instead; raw monkey is separate (Part 24) |

Automatable gaps above are **documented skips**, not silent holes.
