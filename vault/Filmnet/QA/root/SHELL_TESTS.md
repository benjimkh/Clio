---
tags:
  - filmnet
  - qa
aliases:
  - "SHELL TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/SHELL_TESTS.md
source_sha: d50fa8bf52f2c3d34e476424e5f50708c988ed25b296cb8746c2c67691718a55
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Shell UI tests

Tab bar, deep link home, and cross-tab navigation (**SMOKE-01/02**).

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Smoke | `MainActivityLaunchTest` | `FilmnetLaunchUITests` | App launches |
| Navigation | `FilmnetTabNavigationInstrumentedTest` | `FilmnetShellUITests` | Home ↔ Search ↔ Categories |
| Deep link | `FilmnetDeepLinkInstrumentedTest` | — | `https://filmnet.ir/home` |
| Completeness | `FilmnetShellCompletenessInstrumentedTest` | `FilmnetShellUITests` | Combined tab + deep link |

## Run

```bash
./scripts/run-shell-ui-tests.sh
FILMNET_RUN_IOS_SHELL_TESTS=1 ./scripts/run-shell-ui-tests.sh
```

## Honest ceiling

| Gap | Why not automated |
|-----|-------------------|
| Splash / force-update (Part 9) | Separate product hooks; not in this battery |
| Tablet rail (TABLET-01) | Layout variant; manual / tablet CI |
| Orientation flood (Part 24) | Emulator flaky |
