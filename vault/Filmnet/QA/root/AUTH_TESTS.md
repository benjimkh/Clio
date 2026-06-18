---
tags:
  - filmnet
  - qa
aliases:
  - "AUTH TESTS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/AUTH_TESTS.md
source_sha: 5008cd05eaba305b225f4da57d10e58e1bfd6df18cea1c534d45ed432f399863
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Auth Testing — Unit Tests & UI Tests

**Last updated:** 2026-06-02  
**Audience:** Developers, QA, CI  
**Sector:** S02 Auth — see [TEST_SECTORS.md](TEST_SECTORS.md)

Covers everything written for the `core:auth` module and the auth UI flow:

- **Part 1 (Unit)** — KMP `commonTest`: `PINValidator`, `ChangePasswordViewModel`, `AuthViewModel`
- **Part 2 (UI)** — Android Compose instrumented tests + iOS XCUITest

---

## 1. Unit tests

**Location:** `core/auth/src/commonTest/kotlin/ir/filmnet/auth/`

All tests run in `commonTest` via `kotlin.test` and execute on both JVM (Android CI) and Kotlin/Native (iOS CI) from a single source set. Dependencies are hand-written fakes — no mocking framework, which is the 2025+ standard for KMP shared code.

---

### 1a. PIN Validator — 19 tests

**File:** `PINValidatorTest.kt`  
**What it covers:** Every valid and invalid PIN shape the validator can receive.

A valid PIN is exactly 4 ASCII digits. Anything shorter, longer, non-numeric, or using non-ASCII characters (like Persian digits) is rejected.

| # | What we test | Input | Result |
|---|--------------|-------|--------|
| 1 | Empty string | _(nothing)_ | Rejected — too short |
| 2 | Single digit | `1` | Rejected — too short |
| 3 | Two digits | `12` | Rejected — too short |
| 4 | Three digits — just under the limit | `123` | Rejected — too short |
| 5 | Four digits — exactly right | `1234` | **Accepted** |
| 6 | Five digits — just over the limit | `12345` | Rejected — too long |
| 7 | Six digits | `123456` | Rejected — too long |
| 8 | Four zeros | `0000` | **Accepted** (all same digit is fine) |
| 9 | Four nines | `9999` | **Accepted** |
| 10 | Four letters | `abcd` | Rejected — not numeric |
| 11 | Mix of digits and letters | `12ab` | Rejected — not numeric |
| 12 | Digits with a space | `1 23` | Rejected — not numeric |
| 13 | Special characters | `!@#$` | Rejected — not numeric |
| 14 | Persian digit lookalikes | `١٢٣٤` | Rejected — not ASCII digits |
| 15 | `isValid()` with a correct 4-digit PIN | `4321` | Returns `true` |
| 16 | `isValid()` with a too-short PIN | `42` | Returns `false` |
| 17 | `isValid()` with letters | `abcd` | Returns `false` |
| 18 | `isValid()` with a too-long PIN | `12345` | Returns `false` |
| 19 | `isValid()` with empty input | _(nothing)_ | Returns `false` |

---

### 1b. Change Password ViewModel — 19 tests

**File:** `ChangePasswordViewModelTest.kt`  
**What it covers:** All validation rules and every server response the change-password flow can encounter.

#### Validation (runs instantly, no network call)

| # | What we test | Setup | What should happen |
|---|--------------|-------|--------------------|
| 1 | Current password too short (3 chars) | Type `abc` in the current password field | Error: minimum length not met |
| 2 | Current password still too short (5 chars) | Type `abcde` | Error: minimum length not met |
| 3 | New password too short | Type `abc` in the new password field | Error: minimum length not met |
| 4 | New and confirm passwords don't match | Type different values in new / confirm | Error: passwords do not match |
| 5 | Current password is exactly 6 chars (the minimum) | Type `abcdef`, server call succeeds | Change succeeds |

#### Server responses

| # | What we test | Server responds with | What should happen |
|---|--------------|----------------------|--------------------|
| 6 | Successful password change | OK | All fields cleared, success flag set |
| 7 | Wrong current password | 403 Forbidden | Error: wrong current password |
| 8 | Server sends back a display message | 400 with a message body | That message is shown to the user |
| 9 | Other 4xx error (e.g. 422) | 422 Unprocessable | Generic "change failed" error |
| 10 | No internet connection | Network unreachable | Error: no connection |
| 11 | Request times out | Timeout | Error: no connection |
| 12 | Session expired mid-request | 401 Unauthorized | Error: session expired |
| 13 | Unexpected crash in the repository | Runtime exception | Generic "change failed" error |

#### Side-effects when editing fields

| # | What we test | What happens | What should happen |
|---|--------------|--------------|---------------------|
| 14 | Editing current password clears an existing error | Trigger error, then type in current password field | Error disappears |
| 15 | Editing new password clears an existing error | Trigger error, then type in new password field | Error disappears |
| 16 | Editing confirm password clears an existing error | Trigger error, then type in confirm field | Error disappears |
| 17 | `clearError()` removes the error | Trigger error, call `clearError()` | Error disappears |
| 18 | `acknowledgeSuccess()` resets the success state | Complete a change, call `acknowledgeSuccess()` | Success flag is false again |
| 19 | Fresh VM has no pre-filled state | Create a new ViewModel | All fields empty, no error, not loading |

---

### 1c. Phone & OTP formatting — `core:validation`

| File | Tests | Covers |
|------|-------|--------|
| `PhoneNumberValidatorTest` | 15 | Iranian MSISDN normalize/validate (`+98`, `09`, spaces, boundaries) |
| `OtpTtlParserTest` | 8 | OTP TTL `HH:MM:SS` / `MM:SS` / seconds, resend boundary, `formatMmSs` |

### 1d. Auth ViewModel — session & profile selection

| File | Tests | Covers |
|------|-------|--------|
| `AuthViewModelSessionManagementTest` | 3 | `fetchProfiles` failure, logout success/failure |
| `AuthViewModelProfileSelectionTest` | 4 | PIN format, wrong PIN, success, same-profile skip |

### 1e. Auth ViewModel — 28 tests

**File:** `AuthViewModelTest.kt`  
**What it covers:** The full login flow — from phone number entry through OTP / password verification, session management, and logout.

#### Starting state

| # | What we test | What should happen |
|---|--------------|---------------------|
| 1 | App opens fresh with no prior session | All state is empty, no screens shown, no error |

#### Looking up which login method to use (`getApproaches`)

| # | What we test | Server says | What should happen |
|---|--------------|-------------|---------------------|
| 2 | Phone number uses OTP login | OTP only | OTP entry screen shown, code is sent automatically |
| 3 | Phone number uses password login | Password only | Password entry screen shown |
| 4 | New user — must set a password first | New user + password | Password setup screen shown |
| 5 | Server returns no valid method | Empty list | Error shown |
| 6 | Server response is malformed | Null/missing | Treated as empty → error shown |
| 7 | Device is offline | No connection | "No connection" error shown |
| 8 | Phone number is stored for later steps | Any success | `currentMsisdn` in state matches what the user typed |

#### Logging in with OTP

| # | What we test | What should happen |
|---|--------------|---------------------|
| 9 | Correct OTP entered | Auth success event fired, user lands in the app |
| 10 | Wrong OTP entered | Error shown, user and token are cleared |
| 11 | OTP submitted but no internet | "No connection" error shown |
| 12 | Device has too many active sessions | Session management screen shown |

#### Logging in with password

| # | What we test | What should happen |
|---|--------------|---------------------|
| 13 | Correct password entered | Auth success event fired |
| 14 | Wrong password entered | Error shown |
| 15 | Device has too many active sessions | Session management screen shown |

#### Logging out and revoking sessions

| # | What we test | What should happen |
|---|--------------|---------------------|
| 16 | User logs out successfully | State is reset, logout event fired |
| 17 | Logout fails (network error) | Error shown, user stays logged in |
| 18 | Kill-sessions called with no phone number | Error set immediately without a network call |
| 19 | All other sessions revoked successfully | Auth success event fired |
| 20 | Token limit hit but some devices remain | Session device list updated in state |

#### Navigation and UI state

| # | What we test | What should happen |
|---|--------------|---------------------|
| 21 | User goes back from OTP or password screen | OTP and password screen flags are all cleared |
| 22 | User switches from OTP to password approach | Password screen shown, OTP screen hidden |
| 23 | `clearError()` is called | Error disappears |
| 24 | User abandons the auth flow UI | All transient screen flags are cleared |
| 25 | User dismisses the session management dialog | Session management hidden, session/user state cleared |

#### Login context and password setup

| # | What we test | What should happen |
|---|--------------|---------------------|
| 26 | Deep-link sets a video content ID before login | `loginContextVideoContentId` holds that ID |
| 27 | Deep-link context is set to an empty string | Stored as null (not empty string) |
| 28 | User skips the password setup step | Password setup screen hidden, auth success event fired |

---

## 2. UI tests

UI tests run on a real device or simulator. The app must be in a **logged-out (guest) state** before running. Tests that need a live server skip gracefully if the network is not available.

### Before you run

| Platform | How to reset to guest state |
|----------|-----------------------------|
| Android | `adb shell pm clear ir.filmnet` |
| iOS | Delete the app from the simulator, or run `xcrun simctl erase <device-id>` |

### How elements are found

Every button, field, and container is located by a stable string identifier — never by visible text (which changes with language). The table below maps each UI element to its identifier on each platform.

| Screen element | Android tag | iOS accessibility ID |
|----------------|-------------|----------------------|
| Phone number field | `AUTH_PHONE_FIELD` | `authPhoneField` |
| "Continue" / submit button on phone screen | `AUTH_PHONE_SUBMIT` | `authPhoneSubmit` |
| OTP code input | `AUTH_OTP_FIELD` | `authOtpField` |
| "Verify" button on OTP screen | `AUTH_OTP_VERIFY` | `authOtpVerify` |
| "Edit phone number" link on OTP screen | `AUTH_OTP_EDIT_PHONE` | `authOtpEditPhone` |
| Password field | `AUTH_PASSWORD_FIELD` | `authPasswordField` |
| Confirm password field | `AUTH_PASSWORD_CONFIRM` | `authPasswordConfirm` |
| Submit button on password screen | `AUTH_PASSWORD_SUBMIT` | `authPasswordSubmit` |
| Profile selection grid | `AUTH_PROFILE_GRID` | `authProfileGrid` |
| Logout button | `AUTH_PROFILE_LOGOUT` | `authProfileLogout` |
| Session limit screen | `AUTH_SESSION_SCREEN` | `authSessionScreen` |
| Session remove button | `AUTH_SESSION_REMOVE` | `authSessionRemove` |
| Session device row | `AUTH_SESSION_ROW_PREFIX` + id | `authSessionRowPrefix` + id |

---

### 2a. Android — split suites (18 tests)

| File | Scenarios | Tests |
|------|-----------|-------|
| `FilmnetAuthFlowInstrumentedTest` | AUTH-01 phone entry | 4 |
| `FilmnetAuthOtpInstrumentedTest` | AUTH-02/03 OTP | 4 |
| `FilmnetAuthPasswordInstrumentedTest` | AUTH-04 password | 4 |
| `FilmnetAuthSessionManagementInstrumentedTest` | AUTH-07 session limit | 3 |
| `FilmnetAuthProfileSelectionInstrumentedTest` | AUTH-06 profile grid | 2 |
| `FilmnetGuestAuthInstrumentedTest` | AUTH-01 guest entry | 1 |

**Phone entry** — `FilmnetAuthFlowInstrumentedTest.kt`

If the device is not in guest state, every test skips automatically with a clear message rather than failing.

#### Phone number screen (no network required)

| # | Scenario | What we verify |
|---|----------|----------------|
| 1 | Tap the "Login / Register" button on the home screen | The auth overlay opens and shows the phone field and continue button |
| 2 | The phone field starts with the `09` prefix already filled in | The continue button is disabled — an 11-digit number hasn't been entered yet |
| 3 | User types 9 more digits to complete the number | The continue button becomes enabled |
| 4 | User types only 3 more digits (5 total — too short) | The continue button stays disabled |

#### OTP screen (live network required — test skips if server doesn't respond)

| # | Scenario | What we verify |
|---|----------|----------------|
| 5 | User submits a valid phone number | The OTP screen appears with the code field, verify button, and edit-phone link |
| 6 | OTP screen appears but nothing is typed | The verify button is disabled |
| 7 | User taps "Edit phone number" on the OTP screen | The phone entry screen reappears |

#### Password screen (live network required — skips if phone number uses OTP-only approach)

| # | Scenario | What we verify |
|---|----------|----------------|
| 8 | Phone number is set up to use password login | The password screen appears with the password field and submit button |
| 9 | Password screen appears but nothing is typed | The submit button is disabled |
| 10 | User types a valid password (6 or more characters) | The submit button becomes enabled |
| 11 | User types only 5 characters (one short of the minimum) | The submit button stays disabled |

#### Profile selection screen (requires completing the full auth flow — skips otherwise)

| # | Scenario | What we verify |
|---|----------|----------------|
| 12 | User finishes logging in | The profile grid and logout button are both visible |
| 13 | User taps the logout button | The auth overlay is still on screen (a confirmation appears inside it) |

---

### 2b. iOS — split suites (16 tests)

| File | Scenarios | Tests |
|------|-----------|-------|
| `FilmnetAuthFlowUITests` | AUTH-01 phone entry | 4 |
| `FilmnetAuthOtpUITests` | AUTH-02/03 OTP | 4 |
| `FilmnetAuthPasswordUITests` | AUTH-04 password | 4 |
| `FilmnetAuthSessionManagementUITests` | AUTH-07 session limit | 3 |
| `FilmnetAuthProfileSelectionUITests` | AUTH-06 profile grid | 1 |
| `FilmnetGuestAuthUITests` | AUTH-01 guest entry | 1 |

**Phone entry** — `FilmnetAuthFlowUITests.swift`

If the simulator is not in guest state, every test skips with `XCTSkipUnless`. Network-dependent steps skip with `throw XCTSkip(...)` — a skip, never a failure.

#### Phone number screen (no network required)

| # | Scenario | What we verify |
|---|----------|----------------|
| 1 | Tap the "Login / Register" button on the home screen | The auth overlay opens and shows the phone field and continue button |
| 2 | The phone field starts with the `09` prefix already filled in | The continue button is disabled |
| 3 | User types 9 more digits to complete the number | The continue button becomes enabled |
| 4 | User types only 3 more digits (5 total — too short) | The continue button stays disabled |

#### OTP screen (live network required — test skips if server doesn't respond)

| # | Scenario | What we verify |
|---|----------|----------------|
| 5 | User submits a valid phone number | The OTP screen appears with the code field, verify button, and edit-phone link |
| 6 | OTP screen appears but nothing is typed | The verify button is disabled |
| 7 | User taps "Edit phone number" on the OTP screen | The phone entry screen reappears |

#### Password screen (live network required — skips if phone number uses OTP-only approach)

| # | Scenario | What we verify |
|---|----------|----------------|
| 8 | Phone number is set up to use password login | The password screen appears with the password field and submit button |
| 9 | Password screen appears but nothing is typed | The submit button is disabled |
| 10 | User types a valid password (6 or more characters) | The submit button becomes enabled |
| 11 | User types only 5 characters (one short of the minimum) | The submit button stays disabled |

#### Profile selection screen (requires completing the full auth flow — skips otherwise)

| # | Scenario | What we verify |
|---|----------|----------------|
| 12 | User finishes logging in | The profile grid is visible |

> **iOS note:** The auth-flow profile selection screen does not show a logout button (users go back with the system back gesture). The `authProfileLogout` identifier is applied to the logout button in the settings `ProfileView` instead, and will be covered by a separate logged-in test suite.

---

## 3. Files changed

### Created
| File | Purpose |
|------|---------|
| `core/auth/src/commonTest/…/PINValidatorTest.kt` | PIN validator unit tests |
| `core/auth/src/commonTest/…/ChangePasswordViewModelTest.kt` | Change-password ViewModel unit tests |
| `core/auth/src/commonTest/…/AuthViewModelTest.kt` | Auth ViewModel unit tests (28 tests) |
| `apps/androidMobileApp/…/FilmnetAuthFlowInstrumentedTest.kt` | Android Compose UI tests (13 tests) |
| `apps/iosApp/iosAppUITests/FilmnetAuthFlowUITests.swift` | iOS XCUITest suite (12 tests) |

### Modified
| File | What changed |
|------|-------------|
| `FilmnetTestTags.kt` | Added 10 auth screen tag constants |
| `FilmnetAccessibilityID.swift` (app) | Added the same 10 constants for iOS |
| `FilmnetUITestAccessibilityID.swift` (test target) | Mirror of the above for use in test code |
| `AuthEnterPhoneScreen.kt` | Tagged phone field and submit button |
| `AuthOtpScreen.kt` | Tagged OTP field, verify button, and edit-phone link |
| `AuthPasswordWidgets.kt` | Tagged password field, confirm field, and submit button |
| `AuthProfileSelectionScreen.kt` | Tagged profile grid and logout button |
| `EnterNumberView.swift` | Tagged phone field and submit button |
| `FilmnetOtpEntryForm.swift` | Tagged OTP field and verify button |
| `OTPEntryView.swift` | Added an "edit phone number" button and tagged it |
| `PasswordEntryView.swift` | Tagged password field, confirm field, and submit button |
| `ProfileSelectionView.swift` | Tagged the profile grid scroll view |
| `ProfileView.swift` | Tagged the logout button |

---

## 4. Running the tests

### Unit tests (Android + iOS via Kotlin/Native)
```bash
./gradlew :core:auth:test
```

### Android + iOS UI battery (sector runner)
```bash
./scripts/run-auth-ui-tests.sh
FILMNET_RUN_IOS_AUTH_TESTS=1 ./scripts/run-auth-ui-tests.sh
```

Clears app data, then runs guest + full auth flow suites. Requires a connected device/emulator (guest state) and office OTP fixture — see [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md).

### Android UI tests (single class)
```bash
adb shell pm clear ir.filmnet
./gradlew :apps:androidMobileApp:connectedStagingDebugAndroidTest \
  -Pandroid.testInstrumentationRunnerArguments.class=ir.filmnet.FilmnetAuthFlowInstrumentedTest
```

### iOS UI tests (requires a simulator in guest state)
```bash
# Erase the simulator
xcrun simctl erase <device-id>

# Run the suite
xcodebuild test \
  -project apps/iosApp/iosApp.xcodeproj \
  -scheme iosAppUITests \
  -destination 'platform=iOS Simulator,name=iPhone 16' \
  -only-testing:iosAppUITests/FilmnetAuthFlowUITests
```

---

## 5. Adding more tests

**New UI element on an auth screen:**

1. Add the string ID to `FilmnetTestTags.kt` (Android) and both `FilmnetAccessibilityID.swift` files (iOS).
2. Apply `.testTag(FilmnetTestTags.YOUR_TAG)` to the Compose modifier.
3. Apply `.accessibilityIdentifier(FilmnetAccessibilityID.yourTag)` to the SwiftUI view.
4. Add test cases in the matching split suite (`FilmnetAuthOtpInstrumentedTest`, `FilmnetAuthPasswordInstrumentedTest`, etc.) and iOS counterpart.

**New unit test scenario:**

- No async work involved: call the ViewModel method directly and check `state.value`.
- Async work: wrap in `runTest { … advanceUntilIdle() }`.
- Checking for a fired event (e.g. logout, auth success): subscribe to the event flow *before* triggering the action, then assert after `advanceUntilIdle()`.
