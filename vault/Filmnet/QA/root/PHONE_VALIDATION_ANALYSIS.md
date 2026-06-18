---
tags:
  - filmnet
  - qa
aliases:
  - "PHONE VALIDATION ANALYSIS"
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/validation/PHONE_VALIDATION_ANALYSIS.md
source_sha: 2a217f5edbbd4e08283cfc673ea88fe27e7497967c566214db94025f97674d1e
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Phone Validation & Authentication Flow - Comprehensive Code Search Results

## Search Overview
This document contains detailed findings from searching the Filmnet codebase for phone validation, authentication, and persistence logic.

---

## 1. PHONE ENTRY/VALIDATION UI SCREENS

### iOS Implementation
Located: `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/`

#### EnterNumberView.swift
**File Path:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/EnterNumberView.swift`

**Key Components:**
- Phone number input field with placeholder "09"
- Uses `FilmnetPhoneTextField` component for validated input
- Validates phone number using `PhoneNumberValidator.shared.isValidIranianPhoneNumber()`
- Terms & conditions checkbox requirement
- Shows error messages when validation fails
- Tracks `showOTPEntry`, `showPasswordEntry`, `showPasswordSetup` state

**Key Code Snippets:**
```swift
FilmnetPhoneTextField(
    placeholder: languageManager.phonePlaceholder,
    text: $phoneNumber,
    hasError: viewModel.state.error != nil
)

let cleaned = phoneNumber.replacingOccurrences(of: " ", with: "")
viewModel.getApproaches(msisdn: cleaned)
```

**Entry Point Detection:**
- Uses `onChange` watchers to detect when authentication succeeds:
```swift
.onChange(of: viewModel.state.showOTPEntry) { oldValue, newValue in
    debugPrint("🔍 showOTPEntry changed: \(oldValue) → \(newValue), profiles count: \(viewModel.state.profiles.count)")
    if oldValue == true && newValue == false && !viewModel.state.profiles.isEmpty {
        debugPrint("✅ Auth succeeded (via profiles check) - dismissing enter number view")
        onAuthSuccess?()
        presentationMode.wrappedValue.dismiss()
    }
}

.onChange(of: viewModel.lastEvent) { oldValue, newValue in
    if let event = newValue {
        if event is AuthEvent.ProfileSelected {
            debugPrint("✅ Profile selected event - dismissing enter number view")
            onAuthSuccess?()
            presentationMode.wrappedValue.dismiss()
        } else if event is AuthEvent.AuthenticationSuccess {
            debugPrint("✅ Authentication success event - dismissing enter number view")
            onAuthSuccess?()
            presentationMode.wrappedValue.dismiss()
        }
    }
}
```

#### OTPEntryView.swift
**File Path:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/OTPEntryView.swift`

**Key Components:**
- 5-digit OTP input field
- Timer countdown with TTL (time-to-live) from server
- Resend OTP button
- Progress bar showing time remaining
- Validates OTP format before submission

**Key Code Snippets:**
```swift
FilmnetOTPTextField(
    text: $otp,
    placeholder: languageManager.otpPlaceholder,
    hasError: viewModel.state.error != nil,
    onTextChange: { newValue in
        otp = newValue
        if viewModel.state.error != nil {
            viewModel.clearError()
        }
    }
)

FilmnetButton(
    title: languageManager.verify,
    action: {
        viewModel.loginWithOTP(msisdn: phoneNumber, otp: otp)  // VERIFY BUTTON HANDLER
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isOTPValid
)
```

**TTL Timer Logic:**
```swift
private func startTimer(ttl: String) {
    let components = ttl.split(separator: ":").compactMap { Int($0) }
    guard components.count == 3 else { return }
    
    let hours = components[0]
    let minutes = components[1]
    let seconds = components[2]
    
    totalSeconds = (hours * 3600) + (minutes * 60) + seconds
    remainingSeconds = totalSeconds
    
    timer?.invalidate()
    timer = Timer.scheduledTimer(withTimeInterval: 1.0, repeats: true) { _ in
        if remainingSeconds > 0 {
            remainingSeconds -= 1
        } else {
            timer?.invalidate()
        }
    }
}
```

#### PasswordEntryView.swift
**File Path:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/PasswordEntryView.swift`

**Key Components:**
- Password input field with validation (min 6 characters)
- Confirm password field for setup mode
- Displays password mismatch error
- Shows existing password entry or new password setup based on `isPasswordSetup` flag

**Key Code Snippets:**
```swift
FilmnetButton(
    title: isPasswordSetup ? languageManager.setPassword : languageManager.verify,
    action: {
        viewModel.loginWithPassword(msisdn: phoneNumber, password: password)  // PASSWORD VERIFICATION
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isPasswordValid
)

if !isPasswordSetup && availableApproaches.contains(CreatingAccessTokenApproach.password) && availableApproaches.contains(CreatingAccessTokenApproach.otp) {
    Button(action: {
        viewModel.switchToOTP()
    }) {
        Text(languageManager.switchToOTP)
    }
}
```

---

## 2. VALIDATE BUTTON & CLICK HANDLERS

### OTP Verification Handler
**Location:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/OTPEntryView.swift` (Line 174-176)

```swift
FilmnetButton(
    title: languageManager.verify,
    action: {
        viewModel.loginWithOTP(msisdn: phoneNumber, otp: otp)  // <-- BUTTON HANDLER
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isOTPValid
)
```

**Flow:**
1. User enters 5-digit OTP
2. Verify button enabled when `isOTPValid` = true (5 numeric digits)
3. Calls `viewModel.loginWithOTP(msisdn: phoneNumber, otp: otp)`
4. ViewModel executes `loginWithOTPUseCase`
5. Saves user/token to SessionManager on success
6. Updates auth state to trigger dismissal

### Password Verification Handler
**Location:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Auth/Views/Login/PasswordEntryView.swift` (Line 84-91)

```swift
FilmnetButton(
    title: isPasswordSetup ? languageManager.setPassword : languageManager.verify,
    action: {
        viewModel.loginWithPassword(msisdn: phoneNumber, password: password)  // <-- BUTTON HANDLER
    },
    isLoading: viewModel.state.isLoading,
    isEnabled: isPasswordValid
)
```

### ViewModel Handler Chain
**File:** `/Users/benji/AndroidStudioProjects/Filmnet/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthViewModel.kt`

```kotlin
fun loginWithOTP(msisdn: String, otp: String) {
    if (_state.value.isLoading) return
    
    _state.update { it.copy(isLoading = true, error = null) }
    
    viewModelScope.launch {
        loginWithOTPUseCase.execute(msisdn, otp)
            .onSuccess { authResult ->
                handleAuthResult(authResult)  // <-- PROCESSES RESULT
            }
            .onFailure { error ->
                _state.update {
                    it.copy(
                        isLoading = false,
                        error = error.toAuthError()
                    )
                }
            }
    }
}
```

---

## 3. "SAVED SUCCESSFULLY" LOGS LOCATION

### Actual Logging Statements

The codebase does NOT use the phrase "saved successfully" directly. Instead, it uses emoji-prefixed logging in:

**AuthStateManager.kt** - `/Users/benji/AndroidStudioProjects/Filmnet/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthStateManager.kt`

Logging occurs in the `initialize()` method:

```kotlin
suspend fun initialize() {
    println("🔍 AuthStateManager: Starting initialization...")
    _authState.value = AuthState.Loading
    
    val user = sessionManager.getUser()
    val userToken = sessionManager.getUserToken()
    val profileToken = sessionManager.getProfileToken()
    val currentProfile = sessionManager.getCurrentProfile()
    
    println("🔍 AuthStateManager: Retrieved from storage:")
    println("   - user: ${if (user != null) "✓ Found" else "✗ Not found"}")
    println("   - userToken: ${if (userToken != null) "✓ Found" else "✗ Not found"}")
    println("   - profileToken: ${if (profileToken != null) "✓ Found" else "✗ Not found"}")
    println("   - currentProfile: ${if (currentProfile != null) "✓ Found" else "✗ Not found"}")
    
    when {
        user != null && profileToken != null && currentProfile != null -> {
            println("✅ AuthStateManager: Setting state to ProfileSelected")
            _authState.value = AuthState.ProfileSelected(...)
        }
        user != null && userToken != null -> {
            println("🔄 AuthStateManager: User + token found, fetching profiles...")
            // ... fetch profiles
            println("✅ AuthStateManager: Setting state to Authenticated")
        }
        else -> {
            println("⚠️ AuthStateManager: No stored credentials found, setting NotAuthenticated")
            _authState.value = AuthState.NotAuthenticated
        }
    }
}
```

### Where Actual Saves Occur

**LoginWithOTPUseCase.kt** - `/Users/benji/AndroidStudioProjects/Filmnet/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/LoginWithOTPUseCase.kt`

```kotlin
return authRepository.validateOTP(msisdn, request).onSuccess { result ->
    when (result) {
        is AuthResult.Success -> {
            runCatching {
                sessionManager.saveUser(result.user)        // <-- SAVES USER
                sessionManager.saveUserToken(result.token)  // <-- SAVES TOKEN
            }.onFailure { storageError ->
                return Result.failure(
                    Exception("Failed to save session: ${storageError.message}", storageError)
                )
            }
        }
        // ...
    }
}
```

**SelectProfileUseCase.kt** - `/Users/benji/AndroidStudioProjects/Filmnet/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/SelectProfileUseCase.kt`

```kotlin
return profileRepository.switchProfile(profile.id, pin).mapCatching { token ->
    sessionManager.saveProfileToken(token, profile)  // <-- SAVES PROFILE TOKEN & PROFILE
}
```

---

## 4. APP STARTUP LOGIC - PHONE ENTRY PAGE DECISION

### App Launch Flow

**Main Entry Point:** `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/iOSApp.swift`

```swift
@main
struct iOSApp: App {
    @StateObject private var languageManager: LanguageManagerWrapper
    @StateObject private var sessionManager: SessionManagerWrapper
    
    init() {
        debugPrint("🚀 App Launch Started")
        
        // ... DI initialization ...
        
        Shared.DIHelper.shared.initialize(
            baseUrl: AppConfig.baseUrl,
            accessibilityConfig: accessibilityConfig,
            analyticsProvider: Shared.NoOpAnalyticsProvider()
        )
        debugPrint("✅ DI initialized (main thread)")
        
        // Initialize wrappers AFTER DI is ready
        _languageManager = StateObject(wrappedValue: LanguageManagerWrapper.shared)
        _sessionManager = StateObject(wrappedValue: SessionManagerWrapper.shared)
        
        debugPrint("🚀 App Launch Completed (main thread free)")
    }
    
    var body: some Scene {
        WindowGroup {
            ContentView()
                .environmentObject(languageManager)
                .environmentObject(sessionManager)  // <-- PASSED TO ROOT
        }
    }
}
```

### Session Manager Initialization

**SessionManagerWrapper.swift** - `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/Common/SessionManagerWrapper.swift`

```swift
class SessionManagerWrapper: ObservableObject {
    static let shared = SessionManagerWrapper()
    
    private var authStateManager: AuthStateManager
    @Published var authState: AuthState = AuthState.Loading()
    
    private init() {
        guard Shared.DIHelper.shared.isInitialized() else {
            fatalError("DIHelper not initialized...")
        }
        
        do {
            self.authStateManager = try Shared.DIHelper.shared.getAuthStateManager()
        } catch {
            debugPrint("❌ Error getting AuthStateManager: \(error)")
            fatalError("Failed to get AuthStateManager from DIHelper: \(error)")
        }
        
        observeAuthState()
        
        Task {
            await initializeAuthState()  // <-- CHECKS STORED CREDENTIALS
        }
    }
    
    private func initializeAuthState() async {
        debugPrint("🔍 SessionManager: Initializing auth state...")
        do {
            try await authStateManager.initialize()  // <-- LOADS FROM STORAGE
            debugPrint("✅ SessionManager: Auth state initialized successfully")
        } catch {
            debugPrint("⚠️ SessionManager: Error initializing auth state: \(error)")
        }
    }
    
    var isLoggedIn: Bool {
        switch authState {
        case is AuthState.Authenticated, is AuthState.ProfileSelected:
            return true
        default:
            return false
        }
    }
}
```

### Navigation Decision Logic

**HomeView.swift** - `/Users/benji/AndroidStudioProjects/Filmnet/iosApp/iosApp/features/Home/HomeView.swift`

```swift
struct HomeView: View {
    @EnvironmentObject var sessionManager: SessionManagerWrapper
    @State private var showEnterNumber = false
    @State private var showProfile = false
    
    var body: some View {
        NavigationView {
            // ... content ...
            .toolbar {
                ToolbarItem(placement: .navigationBarTrailing) {
                    Button(action: {
                        // Don't allow action during loading state
                        guard !(sessionManager.authState is AuthState.Loading) else { return }
                        
                        if sessionManager.isLoggedIn {
                            showProfile = true        // <-- SHOW PROFILE PAGE IF LOGGED IN
                        } else {
                            showEnterNumber = true    // <-- SHOW PHONE ENTRY IF NOT LOGGED IN
                        }
                    }) {
                        if sessionManager.authState is AuthState.Loading {
                            ProgressView()
                        } else {
                            Image(systemName: "person.circle")
                        }
                    }
                    .disabled(sessionManager.authState is AuthState.Loading)
                }
            }
            .sheet(isPresented: $showEnterNumber) {
                EnterNumberView(onAuthSuccess: {
                    showEnterNumber = false
                })
                .environmentObject(languageManager)
            }
            .sheet(isPresented: $showProfile) {
                ProfileView()
                    .environmentObject(languageManager)
                    .environmentObject(sessionManager)
            }
        }
    }
}
```

**Decision Logic Flow:**
1. App launches → `iOSApp.init()` → DI initialized
2. `SessionManagerWrapper.shared` created → calls `initializeAuthState()`
3. `authStateManager.initialize()` reads from SessionManager storage
4. Checks for stored: user, userToken, profileToken, currentProfile
5. Sets `authState` to:
   - `ProfileSelected` if all 4 items present
   - `Authenticated` if user + userToken present
   - `NotAuthenticated` if nothing found
6. `sessionManager.isLoggedIn` computed property checks authState
7. HomeView toolbar button shows EnterNumberView OR ProfileView based on `isLoggedIn`

---

## 5. PERSISTENCE & STORAGE LOGIC

### Storage Architecture

**Secure Storage Hierarchy:**
1. **SecureStorage** (encrypted) - For sensitive data
2. **PreferencesStorage** - For non-sensitive data

### SessionManager - Core Persistence Interface

**File:** `/Users/benji/AndroidStudioProjects/Filmnet/session/src/commonMain/kotlin/ir/filmnet/session/SessionManager.kt`

Interface definitions:
```kotlin
interface SessionManager {
    suspend fun saveUserToken(token: Token)
    suspend fun getUserToken(): Token?
    
    suspend fun saveProfileToken(token: Token, profile: Profile)
    suspend fun getProfileToken(): Token?
    suspend fun getCurrentProfile(): Profile?
    
    suspend fun saveUser(user: User)
    suspend fun getUser(): User?
    
    suspend fun clearUserToken()
    suspend fun clearProfileToken()
    suspend fun clearAll()
}
```

### SessionManagerImpl - Implementation

**File:** `/Users/benji/AndroidStudioProjects/Filmnet/session/src/commonMain/kotlin/ir/filmnet/session/SessionManagerImpl.kt`

```kotlin
class SessionManagerImpl(
    private val secureStorage: SecureStorage,
    private val json: Json
) : SessionManager {
    
    override suspend fun saveUserToken(token: Token) {
        secureStorage.saveString(KEY_USER_TOKEN, json.encodeToString(token))
    }
    
    override suspend fun saveProfileToken(token: Token, profile: Profile) {
        secureStorage.saveString(KEY_PROFILE_TOKEN, json.encodeToString(token))
        secureStorage.saveString(KEY_CURRENT_PROFILE, json.encodeToString(profile))
    }
    
    override suspend fun saveUser(user: User) {
        secureStorage.saveString(KEY_USER, json.encodeToString(user))
    }
    
    companion object {
        private const val KEY_USER_TOKEN = "filmnet_user_token"
        private const val KEY_PROFILE_TOKEN = "filmnet_profile_token"
        private const val KEY_CURRENT_PROFILE = "filmnet_current_profile"
        private const val KEY_USER = "filmnet_user"
    }
}
```

### Platform-Specific Storage

**iOS Implementation:**
- **SecureStorage:** Uses Keychain
- **PreferencesStorage:** Uses UserDefaults

**Android Implementation:**
- **SecureStorage:** Uses EncryptedSharedPreferences with AES256-GCM encryption
- **PreferencesStorage:** Uses SharedPreferences

### Storage Keys for Phone Validation State

The system uses these storage keys to track validation:

| Key | Purpose | Stored When | Storage Type |
|-----|---------|-------------|--------------|
| `filmnet_user` | User info (name, ID, etc.) | After OTP/password validation succeeds | SecureStorage |
| `filmnet_user_token` | User auth token | After OTP/password validation succeeds | SecureStorage |
| `filmnet_profile_token` | Profile-specific token | After profile selection | SecureStorage |
| `filmnet_current_profile` | Selected profile object | After profile selection | SecureStorage |

### Validation State Tracking

The app determines if phone validation is "complete" by checking:

1. **On App Launch:**
   - Checks if `filmnet_user_token` exists in SecureStorage
   - Checks if `filmnet_profile_token` exists in SecureStorage
   - If both exist → user is validated and profile selected → No phone entry needed

2. **During Auth Flow:**
   - After OTP/password validation → saves `user` and `user_token`
   - Updates `authState` to `Authenticated`
   - After profile selection → saves `profile_token` and `current_profile`
   - Updates `authState` to `ProfileSelected`

3. **Auth State Enum Values:**
   ```kotlin
   // From AuthStateManager
   AuthState.NotAuthenticated      // No validation - show phone entry
   AuthState.Loading               // Checking credentials
   AuthState.Authenticated         // Phone validated, pick profile
   AuthState.ProfileSelected       // Both validated - show home
   ```

---

## 6. KEY FILES SUMMARY

### Kotlin/Shared Code
| File | Purpose |
|------|---------|
| `/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthViewModel.kt` | Main auth logic, handles OTP/password submission |
| `/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthStateManager.kt` | Loads validation state from storage on startup |
| `/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/LoginWithOTPUseCase.kt` | Validates OTP and saves credentials |
| `/auth/src/commonMain/kotlin/ir/filmnet/auth/domain/SelectProfileUseCase.kt` | Saves profile selection |
| `/session/src/commonMain/kotlin/ir/filmnet/session/SessionManagerImpl.kt` | Persistent storage of tokens/user data |
| `/auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthState.kt` | State machine for auth progress |

### iOS UI Code
| File | Purpose |
|------|---------|
| `/iosApp/iosApp/features/Auth/Views/Login/EnterNumberView.swift` | Phone number entry UI |
| `/iosApp/iosApp/features/Auth/Views/Login/OTPEntryView.swift` | OTP verification UI |
| `/iosApp/iosApp/features/Auth/Views/Login/PasswordEntryView.swift` | Password entry/setup UI |
| `/iosApp/iosApp/features/Home/HomeView.swift` | Decides whether to show auth screens |
| `/iosApp/iosApp/Common/SessionManagerWrapper.swift` | Loads validation state on app launch |
| `/iosApp/iosApp/iOSApp.swift` | App entry point |

---

## 7. LOGGING OUTPUT EXAMPLES

### Successful Phone Validation Flow

```
🔍 AuthStateManager: Starting initialization...
🔍 AuthStateManager: Retrieved from storage:
   - user: ✗ Not found
   - userToken: ✗ Not found
   - profileToken: ✗ Not found
   - currentProfile: ✗ Not found
⚠️ AuthStateManager: No stored credentials found, setting NotAuthenticated

// User enters phone and OTP...
🔍 showOTPEntry changed: false → true

// User submits OTP
🔔 AuthEvent received: AuthenticationSuccess
✅ AuthStateManager: Setting state to Authenticated

// User selects profile
🔔 AuthEvent received: ProfileSelected
✅ AuthStateManager: Setting state to ProfileSelected
```

### App Relaunch After Validation

```
🔍 AuthStateManager: Starting initialization...
🔍 AuthStateManager: Retrieved from storage:
   - user: ✓ Found
   - userToken: ✓ Found
   - profileToken: ✓ Found
   - currentProfile: ✓ Found
✅ AuthStateManager: Setting state to ProfileSelected
✅ SessionManager: Auth state initialized successfully
```

---

## Summary

**Phone Entry Shown When:**
- App launches AND no stored credentials found
- User manually clicks logout button

**Phone Entry Hidden When:**
- Valid `userToken` AND `profileToken` exist in secure storage
- Or user completes OTP/password validation and profile selection

**Validation Progress Tracked Via:**
- `AuthState` enum in memory
- Token storage in SecureStorage
- Logged with emoji-prefixed println statements to console

**Key Decision Point:**
- `SessionManagerWrapper.initialize()` on app launch
- Calls `authStateManager.initialize()` to load from storage
- Sets `@Published authState` which HomeView observes
- HomeView shows EnterNumberView if `authState is NotAuthenticated`
