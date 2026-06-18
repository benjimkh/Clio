---
tags:
  - filmnet
  - qa
aliases:
  - "PHONE VALIDATION QUICK REFERENCE"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/validation/PHONE_VALIDATION_QUICK_REFERENCE.md
source_sha: df6b2eb7be1534029030de06fc6d3ee038cba9ca7418c99a69fcb42407814ad7
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Phone Validation Quick Reference Guide

## File Locations (Quick Access)

### UI Screens (iOS)
- **Phone Entry:** `/iosApp/iosApp/features/Auth/Views/Login/EnterNumberView.swift`
- **OTP Entry:** `/iosApp/iosApp/features/Auth/Views/Login/OTPEntryView.swift`
- **Password Entry:** `/iosApp/iosApp/features/Auth/Views/Login/PasswordEntryView.swift`

### Business Logic (Kotlin)
- **Auth ViewModel:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthViewModel.kt`
- **Auth State Manager:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthStateManager.kt`
- **OTP Validation Use Case:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/LoginWithOTPUseCase.kt`
- **Profile Selection:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/SelectProfileUseCase.kt`

### Storage (Kotlin)
- **SessionManager Interface:** `/session/src/commonMain/kotlin/ir/filmnet/session/SessionManager.kt`
- **SessionManager Implementation:** `/session/src/commonMain/kotlin/ir/filmnet/session/SessionManagerImpl.kt`
- **Secure Storage Interface:** `/storage/src/commonMain/kotlin/ir/filmnet/storage/SecureStorage.kt`

### App Startup (iOS)
- **App Entry Point:** `/iosApp/iosApp/iOSApp.swift`
- **Session Wrapper:** `/iosApp/iosApp/Common/SessionManagerWrapper.swift`
- **Home View (Auth Decision):** `/iosApp/iosApp/features/Home/HomeView.swift`

---

## Validate Button Click Handlers

### OTP Verification Button
**Location:** `OTPEntryView.swift` lines 171-181

```swift
FilmnetButton(
    title: languageManager.verify,
    action: {
        viewModel.loginWithOTP(msisdn: phoneNumber, otp: otp)
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isOTPValid
)
```

**Requirements to Enable:**
- `isOTPValid` = true (5 numeric digits)
- Not currently loading

**Action Chain:**
1. → `AuthViewModelWrapper.loginWithOTP()`
2. → `AuthViewModel.loginWithOTP()`
3. → `LoginWithOTPUseCase.execute()`
4. → `SessionManager.saveUser()` + `SessionManager.saveUserToken()`
5. → Update `authState` to `Authenticated`
6. → Emit `AuthEvent.AuthenticationSuccess`

### Password Verification Button
**Location:** `PasswordEntryView.swift` lines 84-92

```swift
FilmnetButton(
    title: isPasswordSetup ? languageManager.setPassword : languageManager.verify,
    action: {
        viewModel.loginWithPassword(msisdn: phoneNumber, password: password)
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isPasswordValid
)
```

**Requirements to Enable:**
- Password length >= 6 characters
- If setup mode: confirm password must match
- Not currently loading

---

## Saved Data Locations

### Storage Keys in SecureStorage (Keychain on iOS)

| Key | Data | Saved When |
|-----|------|-----------|
| `filmnet_user` | User object (JSON) | After OTP/password succeeds |
| `filmnet_user_token` | Auth token (JSON) | After OTP/password succeeds |
| `filmnet_profile_token` | Profile token (JSON) | After profile selection |
| `filmnet_current_profile` | Profile object (JSON) | After profile selection |

### Validation State Decision
The app determines if phone is "validated" by checking:
```kotlin
// In AuthStateManager.initialize()
if (user != null && userToken != null) {
    // Phone validation complete, user authenticated
}
```

---

## App Startup Flow (Decision Point)

**Step 1: App Launch**
```
iOSApp.swift init() 
  → DIHelper.initialize()
  → SessionManagerWrapper.shared created
```

**Step 2: Load Stored State**
```
SessionManagerWrapper.init()
  → await authStateManager.initialize()
    → sessionManager.getUser()
    → sessionManager.getUserToken()
    → sessionManager.getProfileToken()
    → sessionManager.getCurrentProfile()
```

**Step 3: Set Auth State**
```
AuthStateManager.initialize()
  if user && profileToken && currentProfile:
    → AuthState.ProfileSelected (skip phone entry)
  else if user && userToken:
    → AuthState.Authenticated (skip phone entry)
  else:
    → AuthState.NotAuthenticated (SHOW PHONE ENTRY)
```

**Step 4: UI Decision**
```
HomeView observes sessionManager.isLoggedIn
  if false:
    → Show EnterNumberView sheet
  else:
    → Show home content
```

---

## Console Log Messages

### Phone Not Validated (First Launch)
```
🔍 AuthStateManager: Starting initialization...
🔍 AuthStateManager: Retrieved from storage:
   - user: ✗ Not found
   - userToken: ✗ Not found
   - profileToken: ✗ Not found
   - currentProfile: ✗ Not found
⚠️ AuthStateManager: No stored credentials found, setting NotAuthenticated
```

### Phone Validated (Saved to Storage)
```
✅ AuthStateManager: Setting state to Authenticated
// After profile selection:
✅ AuthStateManager: Setting state to ProfileSelected
```

### Subsequent Launch (Credentials Still Present)
```
🔍 AuthStateManager: Retrieved from storage:
   - user: ✓ Found
   - userToken: ✓ Found
   - profileToken: ✓ Found
   - currentProfile: ✓ Found
✅ AuthStateManager: Setting state to ProfileSelected
```

---

## State Machine: AuthState

```
                NotAuthenticated (initial)
                        ↓
                   (user enters phone)
                        ↓
                  Authenticated
         (user has user token, needs to pick profile)
                        ↓
                (user picks profile)
                        ↓
              ProfileSelected
         (user ready to use app, has all tokens)
```

---

## Key Validation Rules

### Phone Number
- Uses `PhoneNumberValidator.isValidIranianPhoneNumber()`
- Format: Iranian phone numbers starting with 09

### OTP
- Must be exactly 5 numeric digits
- TTL provided by server
- Can resend after timer expires

### Password
- Minimum 6 characters
- Must match confirm field in setup mode

---

## Testing & Debugging

### Check Storage State
```kotlin
// In SessionManagerImpl logs
override suspend fun getUser(): User? {
    return secureStorage.getString(KEY_USER)?.let {
        json.decodeFromString<User>(it)
    }
}
```

### Monitor Auth State Changes
```swift
// In SessionManagerWrapper
observeAuthState() // Logs "🔄 SessionManager: Auth state changed"
```

### Check ViewModel State
```swift
// In AuthViewModelWrapper
@Published var state: AuthUiState = AuthUiState.companion.initial()
@Published var lastEvent: AuthEvent?
```

---

## Error Handling

### OTP Validation Failure
```swift
// AuthViewModel.kt
.onFailure { error ->
    _state.update {
        it.copy(
            isLoading = false,
            error = error.toAuthError()
        )
    }
}
```

### Storage Failure
```kotlin
// LoginWithOTPUseCase.kt
.onFailure { storageError ->
    return Result.failure(
        Exception("Failed to save session: ${storageError.message}", storageError)
    )
}
```

---

## Related Files & Cross References

- **Models:** `/models/src/commonMain/kotlin/ir/filmnet/models/auth/`
  - `AuthState.kt` - State machine enum
  - `Token.kt` - Token structure
  - `User.kt` - User data
  - `Profile.kt` - Profile data

- **Network:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/data/config/`
  - `AuthApi.kt` - OTP/password API definitions
  - `AuthApiImpl.kt` - API implementation

- **DI:** `/auth/src/commonMain/kotlin/ir/filmnet/auth/di/`
  - `AuthModule.kt` - Dependency injection setup
