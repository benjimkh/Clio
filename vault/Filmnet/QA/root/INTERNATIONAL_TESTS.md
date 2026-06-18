---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "INTERNATIONAL TESTS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/INTERNATIONAL_TESTS.md
source_sha: 19cc8257514c77b7fc3f2eeae6fe851d6a5c6ed6439196ec35d321fdb8ec1b91
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# International preview UI tests

Sector **S13** — geo-gated TMDB catalog (region picker, international home, catalog detail).

## Scope

- VPN / geo probe → international catalog vs Iran VOD
- Region picker on first launch
- `TmdbCatalogHomeView` / Android `TmdbCatalogRegionPickerScreen`
- Localized catalog copy per region (DE, ES, …)
- Product overview: [INTERNATIONAL_PREVIEW_MODE.md](../product/INTERNATIONAL_PREVIEW_MODE.md)

## Code map

| Area | Path |
|------|------|
| Feature VM / state | `features/tmdbCatalog/` |
| Geo access | `core/shared/.../geoaccess/` |
| Android UI | `apps/androidMobileApp/.../tmdbcatalog/` |
| iOS UI | `apps/iosApp/.../TmdbCatalog/` |

## Status: 🚧 in progress (FS-2149)

| Layer | Android | iOS |
|-------|---------|-----|
| Geo bypass / fixture | ✅ `UiTestGeoGate` + `FILMNET_UI_TEST_GEO_MODE` | 🔲 |
| Region picker | ✅ `FilmnetInternationalInstrumentedTest` + `tmdb_region_picker` tag | 🔲 |
| Catalog home load | ✅ `tmdb_catalog_home` tag | 🔲 |
| Detail from catalog | 🔲 | 🔲 |
| Locale switch | 🔲 | 🔲 |

**Suggested QA IDs** (add to `QA_UI_TEST_SCENARIOS.md` when implementing):

| ID | Scenario |
|----|----------|
| INTL-01 | Force international mode → region picker → home loads |
| INTL-02 | Pick region → catalog strings match locale |
| INTL-03 | Title tap → detail (hero, metadata, trailer) |
| INTL-04 | Return to Iran VOD when geo allows (or VPN off fixture) |

## KMP unit: partial

| Test | Covers |
|------|--------|
| `GeoAccessPolicyTest` | Probe → domestic splash |
| `GeoAccessGateRoutingTest` | Routing table |
| `TmdbCatalogRegionConfigTest` | Locale per region |

## Run

```bash
FILMNET_UI_TEST_GEO_MODE=international ./scripts/run-international-ui-tests.sh
```

## Honest ceiling

| Gap | Notes |
|-----|--------|
| Real geo / VPN | Use KMP test gate or mocked probe in UI tests |
| TMDB API variance | Office fixture or recorded responses |
| Store / auth | International catalog may be browse-only; align with product |

Parent index: [TEST_SECTORS.md](TEST_SECTORS.md)
