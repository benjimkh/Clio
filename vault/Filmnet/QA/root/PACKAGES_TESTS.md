---
tags:
  - filmnet
  - qa
aliases:
  - "PACKAGES TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PACKAGES_TESTS.md
source_sha: b9230b3780e22463f54995c6a108ffef72295f4610a43dd6716dffa994d06968
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Packages UI tests

**PKG-01** — packages screen opens from deep link when logged in (office API plan list).

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Completeness | `FilmnetPackagesCompletenessInstrumentedTest` | `FilmnetPackagesCompletenessUITests` | `https://filmnet.ir/packages` → `packages_screen` |

## Run

```bash
./scripts/run-packages-ui-tests.sh
FILMNET_RUN_IOS_PACKAGES_TESTS=1 ./scripts/run-packages-ui-tests.sh
```

Requires office login fixtures (same as profile battery).

## Honest ceiling

| Gap | Why not automated |
|-----|-------------------|
| PKG-02..04 gift code / Play Billing / StoreKit | Billing sandbox |
| Checkout success return (VOD-06) | Purchase reference fixture |
