---
tags:
  - filmnet
  - qa
aliases:
  - "PHONE VALIDATION INDEX"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/validation/PHONE_VALIDATION_INDEX.md
source_sha: 7ba6bc69f0c56cf3bf32e30688bb986084c877ba7607282d780d1eba9290cb6d
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Phone Validation Code Search - Complete Index

This document indexes all files related to phone validation, authentication, and persistence in the Filmnet app.

Generated: November 7, 2025

## Documentation Files

1. **PHONE_VALIDATION_ANALYSIS.md** (22 KB)
   - Comprehensive 7-section analysis
   - Code snippets and flow diagrams
   - All findings with line numbers
   - Best for deep understanding

2. **PHONE_VALIDATION_QUICK_REFERENCE.md** (7.1 KB)
   - Quick lookup tables
   - File paths and line numbers
   - State machine diagram
   - Best for development reference

3. **PHONE_VALIDATION_INDEX.md** (this file)
   - Complete file listing
   - Cross-references
   - Best for navigation

---

## Complete File Tree

### iOS UI Layer
```
/iosApp/iosApp/
├── iOSApp.swift                                    [App entry point]
├── ContentView.swift                               [Root view]
├── AppConfig.swift                                 [Config]
└── features/
    ├── Auth/
    │   ├── ViewModels/
    │   │   └── AuthViewModelWrapper.swift          [ViewModel wrapper]
    │   └── Views/
    │       ├── Login/
    │       │   ├── EnterNumberView.swift           [Phone entry UI]
    │       │   ├── OTPEntryView.swift              [OTP entry UI]
    │       │   └── PasswordEntryView.swift         [Password entry UI]
    │       └── Profile/
    │           └── ProfileView.swift               [Profile/logout UI]
    └── Home/
        └── HomeView.swift                          [Auth decision point]
└── Common/
    ├── SessionManagerWrapper.swift                 [Session state wrapper]
    ├── MainTabView.swift                           [Main navigation]
    └── LanguageManagerWrapper.swift                [Localization wrapper]
```

### Kotlin/Shared Auth Module
```
/auth/src/
├── commonMain/kotlin/ir/filmnet/auth/
│   ├── viewmodel/
│   │   ├── AuthViewModel.kt                        [Main auth logic]
│   │   ├── AuthStateManager.kt                     [State on startup]
│   │   ├── AuthUiState.kt                          [State data class]
│   │   ├── AuthEvent.kt                            [Event definitions]
│   │   └── AuthError.kt                            [Error types]
│   ├── domain/
│   │   ├── LoginWithOTPUseCase.kt                  [OTP validation + save]
│   │   ├── LoginWithPasswordUseCase.kt             [Password validation + save]
│   │   ├── SendOTPUseCase.kt                       [OTP request]
│   │   ├── GetApproachesUseCase.kt                 [Auth method check]
│   │   ├── SelectProfileUseCase.kt                 [Profile + token save]
│   │   ├── GetProfilesUseCase.kt                   [Get profiles list]
│   │   ├── AuthRepository.kt                       [Auth data interface]
│   │   ├── ProfileRepository.kt                    [Profile data interface]
│   │   └── PINValidator.kt                         [Profile PIN validation]
│   ├── data/
│   │   ├── repository/
│   │   │   ├── AuthRepositoryImpl.kt                [Auth API calls]
│   │   │   └── ProfileRepositoryImpl.kt             [Profile API calls]
│   │   ├── config/
│   │   │   ├── AuthApi.kt                          [Auth API interface]
│   │   │   ├── AuthApiImpl.kt                       [Auth API implementation]
│   │   │   ├── ProfileApi.kt                       [Profile API interface]
│   │   │   └── ProfileApiImpl.kt                    [Profile API implementation]
│   │   ├── model/
│   │   │   ├── OTPResponse.kt                      [OTP TTL response]
│   │   │   ├── LoginWithOtpRequest.kt              [OTP request payload]
│   │   │   ├── AuthResponse.kt                     [Auth response payload]
│   │   │   ├── AuthMapper.kt                       [Response to domain model]
│   │   │   └── ProfileMapper.kt                    [Profile response mapper]
│   │   └── dto/
│   │       ├── OTPValidationResponseDto.kt         [OTP response DTO]
│   │       ├── SetPasswordRequest.kt               [Set password DTO]
│   │       ├── UserProfileViewModelDto.kt          [User profile DTO]
│   │       └── AuthEnums.kt                        [Auth enums]
│   ├── router/
│   │   └── AuthRouter.kt                           [Navigation interface]
│   └── di/
│       ├── AuthModule.kt                           [Common DI setup]
│       ├── AuthModule.android.kt                   [Android specific DI]
│       └── AuthModule.ios.kt                       [iOS specific DI]
└── commonTest/kotlin/ir/filmnet/auth/
    └── data/config/
        └── AuthApiImplTest.kt                      [Auth tests]
```

### Session Management Module
```
/session/src/
├── commonMain/kotlin/ir/filmnet/session/
│   ├── SessionManager.kt                           [Session interface]
│   ├── SessionManagerImpl.kt                        [Session implementation]
│   └── di/
│       └── SessionModule.kt                        [Session DI setup]
```

### Storage Module
```
/storage/src/
├── commonMain/kotlin/ir/filmnet/storage/
│   ├── SecureStorage.kt                            [Secure storage interface]
│   ├── PreferencesStorage.kt                       [Preferences interface]
│   └── di/
│       └── StorageModule.kt                        [Storage DI setup]
├── androidMain/kotlin/ir/filmnet/storage/
│   ├── SecureStorage.android.kt                    [EncryptedSharedPrefs impl]
│   ├── PreferencesStorage.android.kt               [SharedPrefs impl]
│   └── di/
│       └── StorageModule.android.kt                [Android DI]
└── appleMain/kotlin/ir/filmnet/storage/
    ├── SecureStorage.ios.kt                        [Keychain impl]
    ├── PreferencesStorage.ios.kt                   [UserDefaults impl]
    └── di/
        └── StorageModule.ios.kt                    [iOS DI]
```

### Models Module (Data Classes)
```
/models/src/commonMain/kotlin/ir/filmnet/models/auth/
├── User.kt                                         [User model]
├── Token.kt                                        [Token model]
├── Profile.kt                                      [Profile model]
├── Device.kt                                       [Device model]
├── AuthState.kt                                    [Auth state enum]
├── AuthError.kt                                    [Auth error model]
├── AuthResult.kt                                   [Auth result sealed class]
├── Credentials.kt                                  [Login credentials]
├── UserConditionalFlag.kt                          [User flags]
└── CreatingAccessTokenApproach.kt                  [Auth method enum]
```

---

## Key Data Flows

### Authentication Flow
```
User Phone Number
    ↓
EnterNumberView → validate phone
    ↓
AuthViewModel.getApproaches(msisdn)
    ↓
Shows OTPEntryView OR PasswordEntryView
    ↓
OTPEntryView → verify button → loginWithOTP()
PasswordEntryView → verify button → loginWithPassword()
    ↓
LoginWithOTPUseCase.execute() / LoginWithPasswordUseCase.execute()
    ↓
SessionManager.saveUser() + SessionManager.saveUserToken()
    ↓
AuthStateManager updates to Authenticated
    ↓
AuthEvent.AuthenticationSuccess emitted
    ↓
HomeView closes EnterNumberView sheet
```

### Startup Flow
```
iOSApp.swift init()
    ↓
DIHelper.initialize()
    ↓
SessionManagerWrapper.shared
    ↓
authStateManager.initialize()
    ↓
SessionManager.getUser() + SessionManager.getUserToken() etc.
    ↓
SecureStorage.getString(KEY_USER_TOKEN) [from Keychain on iOS]
    ↓
AuthStateManager sets authState based on stored data
    ↓
HomeView observes authState
    ↓
if NotAuthenticated → show EnterNumberView
else → show home content
```

### Profile Selection Flow
```
User selects profile in Authenticated state
    ↓
SelectProfileUseCase.execute()
    ↓
SessionManager.saveProfileToken(token, profile)
    ↓
AuthStateManager updates to ProfileSelected
    ↓
AuthEvent.ProfileSelected emitted
    ↓
EnterNumberView dismisses
```

---

## Storage Keys Reference

### SecureStorage (Encrypted - Keychain on iOS)

| Key | Type | Example Value |
|-----|------|---|
| `filmnet_user` | JSON | `{"id": 12345, "msisdn": "+989123456789", ...}` |
| `filmnet_user_token` | JSON | `{"value": "eyJ0eXAi...", "expiresAt": 1699...}` |
| `filmnet_profile_token` | JSON | `{"value": "eyJ0eXAi...", "expiresAt": 1699...}` |
| `filmnet_current_profile` | JSON | `{"id": 1, "name": "Profile1", "pin": null, ...}` |

---

## State Machine Diagram

```
Entry Point: NotAuthenticated (app first launch with no saved tokens)
     ↓
     ├─→ [User enters phone and gets OTP/password prompt]
     │
     └─→ [User validates OTP/Password]
          ↓
          └─→ Authenticated (user token saved)
               ↓
               ├─→ [User selects profile]
               │
               └─→ ProfileSelected (profile token saved)
                    ↓
                    └─→ [Ready to use app]

Logout Path:
     ProfileSelected/Authenticated
          ↓
          └─→ SessionManager.clearAll()
               ↓
               └─→ NotAuthenticated
```

---

## Validation Rules

### Phone Number
- Iranian format: 09XXXXXXXXX (11 digits)
- Validated by: `PhoneNumberValidator.isValidIranianPhoneNumber()`
- Trimmed of spaces before API call

### OTP
- Length: exactly 5 numeric digits
- Validated by: `isOTPValid` in OTPEntryView.swift
- TTL: provided by server in format HH:MM:SS
- Can resend after timer expires

### Password
- Length: minimum 6 characters
- Setup mode: must match confirm field
- Validated by: `isPasswordValid` in PasswordEntryView.swift

### Profile PIN (optional)
- Validated by: `PINValidator.isValid()`
- Only required if profile has PIN protection

---

## Console Logging

### Key Log Statements

**App Startup (No saved credentials):**
```
🔍 AuthStateManager: Starting initialization...
⚠️ AuthStateManager: No stored credentials found, setting NotAuthenticated
```

**After Successful OTP/Password:**
```
✅ AuthStateManager: Setting state to Authenticated
```

**After Profile Selection:**
```
✅ AuthStateManager: Setting state to ProfileSelected
```

**Subsequent App Launch (With saved credentials):**
```
🔍 AuthStateManager: Retrieved from storage:
   - user: ✓ Found
   - userToken: ✓ Found
   - profileToken: ✓ Found
   - currentProfile: ✓ Found
✅ AuthStateManager: Setting state to ProfileSelected
```

---

## Related Configuration

### Build/DI Configuration
- `/auth/src/commonMain/kotlin/ir/filmnet/auth/di/AuthModule.kt`
- DIHelper initialization in iOSApp.swift

### API Configuration
- Base URL: From AppConfig.baseUrl
- Default: "https://filmnet.ir/api-v2"

### Localization Keys
- `languageManager.phonePlaceholder`
- `languageManager.enterPhoneNumber`
- `languageManager.enterOTP`
- `languageManager.verify`
- `languageManager.password`
- `languageManager.logout`
- See LanguageManager for full list

---

## Testing Checklist

- [ ] Phone validation (valid/invalid formats)
- [ ] OTP submission with correct/incorrect codes
- [ ] OTP timer countdown and resend
- [ ] Password minimum length validation
- [ ] Password confirmation matching
- [ ] Secure storage of tokens
- [ ] App restart without re-authentication
- [ ] Logout clears all stored data
- [ ] Profile selection persists after restart
- [ ] Error handling and display
- [ ] Network timeout handling
- [ ] Concurrent request prevention (isLoading flag)

---

## Cross-References

**Related Documentation:**
- Architecture docs: ARCHITECTURE_SUMMARY.md
- Clean architecture: CLEAN_ARCHITECTURE_STANDARDS.md

**Related Modules:**
- Network: `/network/` - HTTP client and network layer
- Models: `/models/` - Data classes
- Session: `/session/` - Session persistence
- Storage: `/storage/` - Secure and regular storage
- Validation: `/validation/` - Input validation utilities

---

## Quick Navigation

To quickly find something, use:
```
grep -r "search term" /Users/benji/AndroidStudioProjects/Filmnet --include="*.kt" --include="*.swift"
```

Or check the specific file paths in this index with absolute paths like:
```
cat /Users/benji/AndroidStudioProjects/Filmnet/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthViewModel.kt
```
