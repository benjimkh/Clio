---
tags:
  - filmnet
  - qa
aliases:
  - "AUTH TEST ACCOUNTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/AUTH_TEST_ACCOUNTS.md
source_sha: 3acca8d66a82422c4a955c50b2b635294eeaa6ff3f90f032ed1c6225a9a82709
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Auth test accounts (office network)

Credentials for instrumented / XCUITest login flows. Valid **only on the office network** (VPN/LAN).

| Setting | Value |
|--------|--------|
| Phone | `09370384415` |
| Nightly / staging OTP | `63111` |
| Production OTP | `33222` |

## Environment variables

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_PHONE` | Full MSISDN (default: office phone above) |
| `FILMNET_UI_TEST_OTP` | OTP code for the test run |
| `FILMNET_UI_TEST_PASSWORD` | Password path (if account uses password auth) |
| `FILMNET_UI_TEST_PROFILE_PIN` | Profile PIN when switching locked profiles |
| `FILMNET_UI_TEST_USE_OFFICE_FIXTURES` | `true` (default) — use built-in office OTP when OTP env unset |
| `FILMNET_UI_TEST_EXPECT_MULTI_PROFILE` | `true` (default) — account has multiple profiles |
| `FILMNET_UI_TEST_CONTENT_ID` | Valid staging content UUID for video detail UI tests |
| `FILMNET_UI_TEST_SERIES_CONTENT_ID` | Serial content UUID for episode/season tests |
| `FILMNET_UI_TEST_CONTENT_SLUG` | Optional slug for content deep links (default: `smoke-title`) |

Android Gradle runner args:

```bash
-Pandroid.testInstrumentationRunnerArguments.FILMNET_UI_TEST_OTP=63111
```

iOS: set the same keys in `XCUIApplication.launchEnvironment` or export before `run-ios-ui-tests.sh`.

## Run scripts

```bash
./scripts/run-profile-ui-tests.sh
./scripts/run-video-detail-ui-tests.sh
FILMNET_AUTH_TEST_VARIANT=production ./scripts/run-profile-ui-tests.sh
FILMNET_RUN_IOS_PROFILE_TESTS=1 ./scripts/run-profile-ui-tests.sh
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-video-detail-ui-tests.sh
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
./scripts/run-search-ui-tests.sh
```

See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md), [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md).
