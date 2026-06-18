---
tags:
  - filmnet
  - qa
aliases:
  - "TABLET TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/TABLET_TESTS.md
source_sha: 867b7afa68852555b076cc733eb3222d1b073bf9cc7c2b8126fb67f3f8788f55
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Tablet layout UI tests

**Spec:** [HOME_TABLET_LAYOUT.md](../development/HOME_TABLET_LAYOUT.md)

## Suites

| Layer | Android | iOS | Scenario |
|-------|---------|-----|----------|
| TABLET-01 | `FilmnetTabletLayoutInstrumentedTest` | `FilmnetTabletLayoutUITests` | Rail + tab round-trip |
| TABLET-02 | `FilmnetTabletOrientationInstrumentedTest` | — | Landscape rail → portrait phone chrome → landscape |

Phone / phone AVD **skip** tablet tests (`Assume` on `smallestScreenWidthDp` / iPhone). iOS requires **iPad** (`UIDevice.userInterfaceIdiom == .pad`).

## Run

```bash
./scripts/run-tablet-ui-tests.sh
FILMNET_RUN_IOS_TABLET_TESTS=1 ./scripts/run-tablet-ui-tests.sh
```

## Android instrumented (detail)

| Class | Scenario | Device |
|-------|----------|--------|
| `FilmnetTabletLayoutInstrumentedTest` | TABLET-01 rail + tab round-trip | Tablet sw ≥ 600dp, **landscape** |
| `FilmnetTabletOrientationInstrumentedTest` | TABLET-02 orientation / chrome policy | Tablet sw ≥ 600dp |

**MIUI / Xiaomi:** if `adb install` fails with `INSTALL_FAILED_USER_RESTRICTED`, use `cmd package install` — see [.cursor/skills/filmnet-android-ui-tests/SKILL.md](../../.cursor/skills/filmnet-android-ui-tests/SKILL.md).

Prefer `./scripts/run-tablet-ui-tests.sh` (runs TABLET-01 + TABLET-02). Single class:

```bash
export ANDROID_SERIAL=<device-id>
./scripts/run-tablet-ui-tests.sh
```

## Unit (KMP sizing)

`designSystem/sizing/src/commonTest/.../TabletPresentationPolicyTest.kt`, `HomeWidgetLayoutTest.kt`, `AppShellPolicyTest.kt`, `CategoryLayoutTest.kt`
