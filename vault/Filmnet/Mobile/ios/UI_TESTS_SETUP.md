---
tags:
  - filmnet
  - mobile
aliases:
  - "UI TESTS SETUP"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: ios
source_repo: filmnet-kmp
source_path: docs/ios/UI_TESTS_SETUP.md
source_sha: cc318c0f594fc52fdef408c11970aeb09252f78fd4ba7312d1b4bd2b8877e03e
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# iOS UI tests (XCUITest) — setup, run, and parity with Android

**Audience:** QA automation, iOS engineers, CI  
**App target:** `iosApp` → product **Filmnet.app**  
**Test target:** `iosAppUITests` → **iosAppUITests.xctest** (wired in `iosApp.xcodeproj`)  
**Manual QA scenarios:** [docs/testing/QA_UI_TEST_SCENARIOS.md](../testing/QA_UI_TEST_SCENARIOS.md) (Android + iOS)

The iOS doc was previously a short “add target in Xcode” note because **only Android had an in-repo test target**. The UITest bundle is now part of the Xcode project; this document matches the depth of the Android instrumented-test section.

---

## Why Android looked “bigger” before

| Topic | Android | iOS (before) | iOS (now) |
|--------|---------|--------------|-----------|
| Test target in repo | `androidInstrumentedTest` in Gradle | Not in `project.pbxproj` | **`iosAppUITests` target added** |
| Run command | `./gradlew connected*AndroidTest` | Manual Xcode steps only | **`scripts/run-ios-ui-tests.sh`** |
| Stable selectors | `FilmnetTestTags` + Compose | Few accessibility IDs | **`FilmnetAccessibilityID`** + **`FilmnetUITestAccessibilityID`** |
| Test classes | 5 instrumented classes | 2 files, not buildable | **6 XCUITest classes** (parity) |
| Deep link in tests | `FilmnetDeepLinkCoordinator` | Not implemented | **`FILMNET_UI_TEST_DEEP_LINK` env** |

---

## Architecture

```
iosApp (Filmnet.app)
├── SwiftUI UI + accessibilityIdentifier (FilmnetAccessibilityID.swift)
├── DeepLinkCoordinator (+ KMP AppDeepLinkParser)
└── ContentView splash → isShellReady → applies deferred / UI-test URLs

iosAppUITests (XCUITest, separate process)
├── FilmnetUITestCase (launch, wait for tab bar, tab index helpers)
├── FilmnetUITestAccessibilityID (same string constants as Android)
└── Test classes (launch, tabs, guest auth, search, deep link)
```

**Important:** XCUITest runs in a **separate process**. Tests cannot call `DeepLinkCoordinator` directly. Deep links in tests use:

1. **`FILMNET_UI_TEST_DEEP_LINK`** launch environment (read when shell becomes ready), or  
2. **`xcrun simctl openurl`** for manual / shell-driven checks.

---

## Project layout

| Path | Purpose |
|------|---------|
| `apps/iosApp/iosApp/Common/FilmnetAccessibilityID.swift` | IDs on production UI |
| `apps/iosApp/iosAppUITests/*.swift` | XCUITest sources |
| `apps/iosApp/iosAppUITests/FilmnetUITestAccessibilityID.swift` | Same IDs for test target (compile-time) |
| `apps/iosApp/iosApp.xcodeproj` | `iosApp` + **`iosAppUITests`** targets |
| `scripts/run-ios-ui-tests.sh` | CI/local test runner |

---

## Accessibility / test identifiers

Aligned with Android `FilmnetTestTags`:

| Identifier | UI element |
|------------|------------|
| `main_tab_bar` | TabView root |
| `tab_home` / `tab_search` / `tab_categories` | Tab roots |
| `home_feed_list` | Home feed `ScrollView` |
| `home_login_register` | Guest login toolbar button |
| `home_profile_avatar` | Profile avatar button |
| `search_query_field` | Search text field container |
| `search_filter_button` | Filter control |
| `categories_screen` | Categories root `ZStack` |
| `auth_entry_overlay` | `EnterNumberView` sheet |
| `profile_overlay` | `ProfileView` hub |

**Tab switching in tests:** use **tab bar index** `0 / 1 / 2` (labels are localized). Identifiers assert screen content after switch.

---

## Test classes (parity with Android)

| iOS class | Android class | What it verifies |
|-----------|---------------|------------------|
| `FilmnetLaunchUITests` | `MainActivityLaunchTest` (+ shell) | Tab bar; feed or guest/login/profile |
| `FilmnetTabNavigationUITests` | `FilmnetTabNavigationInstrumentedTest` | Home → Search → Categories → Home |
| `FilmnetGuestAuthUITests` | `FilmnetGuestAuthInstrumentedTest` | Login CTA → auth sheet (guest only) |
| `FilmnetSearchUITests` | `FilmnetSearchInstrumentedTest` | Search field + filter; type query |
| `FilmnetDeepLinkUITests` | `FilmnetDeepLinkInstrumentedTest` | `https://filmnet.ir/home` via launch env |

---

## Prerequisites

1. **macOS** with Xcode 16+ (project `IPHONEOS_DEPLOYMENT_TARGET = 18.2`).
2. **Simulator** booted, or plug in a device (device needs signing team configured). Avoid **iPhone 12 mini** / **13 mini** if you see a red `rdar:45025538` status bar — use **`Filmnet iPhone 12`** instead: `./scripts/fix-simulator-rdar-45025538.sh --boot-fallback` ([SIMULATOR_RDAR_45025538.md](SIMULATOR_RDAR_45025538.md)).
3. **Network** — tests hit real API (staging/nightly via `AppConfig`).
4. **Shared framework** after KMP changes:
   ```bash
   ./apps/iosApp/build-framework.sh
   ```
5. **Guest-only tests:** reset simulator content or delete app:
   ```bash
   xcrun simctl erase booted   # destructive — wipes simulator
   # or: long-press app → Delete App
   ```
6. **Force update:** if startup-info blocks the shell, UI tests hang on splash — use a staging build without blocking force update.

---

## Run tests

### Recommended — script

```bash
./scripts/run-ios-ui-tests.sh
```

Environment overrides:

```bash
FILMNET_IOS_TEST_DESTINATION='platform=iOS Simulator,name=Filmnet iPhone 12' \
# or: name=iPhone 17 Pro — avoid iPhone 12 mini / 13 mini (rdar:45025538)
FILMNET_IOS_ONLY_TESTING='iosAppUITests/FilmnetTabNavigationUITests' \
./scripts/run-ios-ui-tests.sh
```

### Xcode

1. Open `apps/iosApp/iosApp.xcodeproj`.
2. Scheme **iosApp** → **Product → Test** (⌘U).
3. Tests appear under **iosAppUITests**.

### xcodebuild (manual)

```bash
cd apps/iosApp
./build-framework.sh
xcodebuild test \
  -project iosApp.xcodeproj \
  -scheme iosApp \
  -destination 'platform=iOS Simulator,name=iPhone 17' \
  -only-testing:iosAppUITests
```

### Single test class

```bash
-only-testing:iosAppUITests/FilmnetGuestAuthUITests
```

---

## Deep link testing

### Automated (XCUITest)

`FilmnetDeepLinkUITests` sets:

```swift
app.launchEnvironment["FILMNET_UI_TEST_DEEP_LINK"] = "https://filmnet.ir/home"
```

`DeepLinkCoordinator` applies this when `isShellReady` becomes `true` (see `consumeUITestDeepLinkIfPresent()`).

### Manual — Simulator

Replace `{UUID}` / `{ref}` with real test values:

```bash
xcrun simctl openurl booted "https://filmnet.ir/home"
xcrun simctl openurl booted "https://filmnet.ir/profile"
xcrun simctl openurl booted "https://filmnet.ir/packages?code=TEST"
xcrun simctl openurl booted "https://filmnet.ir/contents/{UUID}"
xcrun simctl openurl booted "ios://filmnet.ir/contents/{UUID}/{purchaseRef}"
xcrun simctl openurl booted "https://filmnet.ir/cinemaOnline/{UUID}/{purchaseRef}"
xcrun simctl openurl booted "filmnet://offlinevideolist"
```

### iOS-specific deep link expectations

| URL | Logged in | Expected |
|-----|-----------|----------|
| `/profile` | Guest | Home tab only; **no** profile push (route cleared) |
| `/profile` | Profile selected | `ProfileView` on **Home** stack |
| `/contents/{uuid}` | Any | Home tab + video detail on Home stack |
| Before splash ends | Any | Queued in `deferredURL`, then applied |

Full matrix: [QA_UI_TEST_SCENARIOS.md § Deep links](../testing/QA_UI_TEST_SCENARIOS.md).

---

## iOS vs Android — automation differences

| Topic | Android | iOS |
|--------|---------|-----|
| Framework | Compose UI Test + JUnit4 | XCUITest |
| Selectors | `Modifier.testTag` + `testTagsAsResourceId` | `accessibilityIdentifier` |
| Auth UI | Full-screen overlay | **Sheet** (`EnterNumberView`) |
| Profile | Overlay `NavHost` | **NavigationStack** push |
| Tab switch | Tap `testTag` on tab column | Tab bar **index** 0/1/2 |
| Deep link in test | Call coordinator in-process | Launch env or `simctl openurl` |
| Run | Gradle `connected*AndroidTest` | `xcodebuild test` / script |
| Flavors | `staging` / `production` | Single Debug/Release (API via `AppConfig`) |

---

## Troubleshooting

| Symptom | Likely cause | Fix |
|---------|----------------|-----|
| Build fails: Shared not found | KMP framework missing | `./apps/iosApp/build-framework.sh` |
| Tests skip guest auth | Still logged in | Delete app / erase simulator |
| Hang on splash | Force update / slow auth | Staging build; check network |
| `home_feed_list` not found | Slow API / empty feed | Wait longer; check guest login visible (launch test allows either) |
| Search field not found | Wrong element type | Test tries `textFields` and `otherElements` |
| Code signing error on device | Empty `DEVELOPMENT_TEAM` | Set team in Xcode for iosApp + iosAppUITests |
| UITests not in scheme | Old scheme cache | Re-open project; scheme includes `iosAppUITests` testable |

---

## CI integration (example)

```yaml
# GitHub Actions fragment
- name: iOS UI tests
  run: |
    xcrun simctl boot "iPhone 16" || true
    ./scripts/run-ios-ui-tests.sh
```

Use a macOS runner. Cache `core/shared/build` and `apps/iosApp/Frameworks` when possible.

---

## Adding new tests

1. Add `accessibilityIdentifier` on the SwiftUI view (and mirror in `FilmnetUITestAccessibilityID.swift` if needed).
2. Add a new `*UITests.swift` under `iosAppUITests/` (auto-included via synchronized folder).
3. Extend `FilmnetUITestCase` with shared waits/helpers.
4. Document the scenario ID in [QA_UI_TEST_SCENARIOS.md](../testing/QA_UI_TEST_SCENARIOS.md).
5. Add Android equivalent in `androidInstrumentedTest` when possible.

### Automation backlog (both platforms)

- Logged-in profile hub flows  
- Bookmarks add/remove  
- Video detail watch (staging title + test account)  
- Packages / StoreKit sandbox purchase  
- Parameterized deep link matrix  
- CI job running Android + iOS in parallel  

---

## Related docs

- [QA_UI_TEST_SCENARIOS.md](../testing/QA_UI_TEST_SCENARIOS.md) — manual scenarios (both platforms)  
- [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) — Hub
- [development/IOS_DEVELOPMENT.md](../development/IOS_DEVELOPMENT.md) — Shared framework rebuild, wrappers  
- [docs/deeplinking/](../deeplinking/) — URL patterns (if present)  
- Android tests: `apps/androidMobileApp/src/androidInstrumentedTest/`
