---
upstream_removed_at: 2026-06-10T11:49:16+00:00
tags:
  - filmnet
  - qa
aliases:
  - "CROSS CUTTING TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/CROSS_CUTTING_TESTS.md
source_sha: 6ad8f431924ee7af0d366b43f9937c5e2395ad7e324eb0417d11aa8783ef392f
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: removed
clio_mirror: true
---

> ⚠ Removed from upstream repo (2026-06-10T11:49:16+00:00)

# Cross-cutting tests (S15)

Localization completeness, design-token audit, shimmer dimension policy, and Part 24 global stress/monkey suites.

## Status: ✅ shipped (FS-2159)

| Layer | Android | KMP unit |
|-------|---------|----------|
| Localization EN+FA parity | — | ✅ `LocalizationCompletenessTest`, `LocalizationRtlTest` |
| Design token hex audit | — | ✅ `DesignTokenExhaustiveTest` |
| Shimmer skeleton dimensions | — | ✅ `FilmnetShimmerDimensionsTest` |
| Global tab/back stress | ✅ `FilmnetMonkeyNavigationTest` | — |
| Home feed scroll stress | ✅ `FilmnetWidgetFeedStressTest` | — |
| Mixed deep-link flood | ✅ `FilmnetDeepLinkFloodTest` | — |
| Low memory trim | ✅ `FilmnetLowMemoryTest` | — |

## Run

```bash
./scripts/run-cross-cutting-ui-tests.sh
```

### KMP unit only

```bash
./gradlew :core:localization:allTests :designSystem:theme:allTests :designSystem:sizing:allTests
```

### Android instrumented only

```bash
FILMNET_UI_TEST_GLOBAL_NAV_STRESS_ITERATIONS=200 \
  ./gradlew :apps:androidMobileApp:connectedStagingDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=ir.filmnet.monkey.FilmnetMonkeyNavigationTest
```

## Jira

- Parent: [FS-2159](https://issues.scratnet.com/browse/FS-2159)
- Subtasks: FS-2160 (localization), FS-2161 (tokens/shimmer), FS-2162 (Part 24 stress)

See also [TEST_PLAN.md](TEST_PLAN.md) Part 7 and Part 24.
