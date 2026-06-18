---
tags:
  - filmnet
  - mobile
aliases:
  - "BEST PRACTICES GAPS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/BEST_PRACTICES_GAPS.md
source_sha: b20e423b1295f94b423de8112341da1262b0ffd46ae8c7c8b9ead397adc6fbc7
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Best-practices gap tracker

Living checklist from the project audit. Update when items land.

**Last updated:** 2026-05-30

---

## Critical / high — done

- [x] CI runs `./gradlew preCommitVerification` (`.github/workflows/pre-commit-verification.yml`)
- [x] iOS CI — macOS XCUITest workflow (`.github/workflows/ios-verification.yml`)
- [x] iOS hardcoded `Text("…")` migrated to `StringKey` + guard script
- [x] Debug `println` removed from shared Kotlin production paths
- [x] Branch ruleset JSON includes required status checks (import on GitHub)

---

## Medium — done

- [x] **Git hooks onboarding** — README + [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) step 0; [DETEKT_GUIDE.md](../standards/DETEKT_GUIDE.md)
- [x] **Dependabot** — `.github/dependabot.yml` (Gradle + GitHub Actions)
- [x] **Detekt baseline burn-down policy** — `scripts/verify-detekt-baseline-budget.sh` in `preCommitVerification`; budget in `apps/androidMobileApp/detekt-baseline-budget.txt` (**234**, was 306)
- [x] **HomeFeedCoilPrefetch detekt debt** — split into `HomeFeedCoilPrefetch.kt` + `HomeFeedCoilPrefetchEnqueue.kt`; removed broad `@Suppress` from entry file
- [x] **iOS layout test coverage** — `FilmnetLayoutMetricsTests` in dedicated `iosAppTests` target (KMP SSOT parity)
- [x] **Dedicated `iosAppTests` unit target** — `iosAppTests` + `scripts/run-ios-unit-tests.sh`; CI runs unit tests before XCUITest
- [x] **TEST_PLAN profile/player/widgets (core)** — KMP unit tests (profile, VCD, filters, age access, watch button, HTML strip, teaser peek); Android instrumented smoke (home feed, widgets, profile hub, video detail deep link); iOS XCUITest smoke (home feed, profile hub); stable test tags on Android + iOS

---

## Medium — still open

- [ ] Complete remaining `TEST_PLAN.md` edge-case matrices (per-widget instrumented suites, full player chrome, every profile sub-screen)
- [ ] Reduce Detekt baseline below **234** over time

---

## Lower priority

- [ ] Certificate pinning (if required by security policy)
- [ ] Release runbook maturity in `CLIENT_APPS.md`
- [ ] Periodic accessibility audit (tablet + RTL)
- [ ] Android ↔ iOS parity checklist for new features
