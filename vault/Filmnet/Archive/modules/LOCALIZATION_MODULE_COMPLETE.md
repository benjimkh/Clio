---
tags:
  - filmnet
  - archive
aliases:
  - "LOCALIZATION MODULE COMPLETE"
cssclasses:
  - team-archive
  - clio-mirror
team: Archive
topic: modules
source_repo: filmnet-kmp
source_path: docs/archive/modules/LOCALIZATION_MODULE_COMPLETE.md
source_sha: 36c801a299beed78e209217d9adefd00e9b13bcc575f6994ea03aa480b0653c1
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Localization Module - Complete Reference Guide 🌍

> **Super Comprehensive Documentation** covering all edge cases, gray areas, and platform specifics.

---

## Table of Contents

1. [Overview](#overview)
2. [Module Structure](#module-structure)
3. [Core Components](#core-components)
4. [Setup & Initialization](#setup--initialization)
5. [API Reference](#api-reference)
6. [String Management](#string-management)
7. [Adding New Languages](#adding-new-languages)
8. [Usage Examples](#usage-examples)
9. [Platform-Specific Implementation](#platform-specific-implementation)
10. [Edge Cases & Gray Areas](#edge-cases--gray-areas)
11. [Integration with Other Modules](#integration-with-other-modules)
12. [Troubleshooting](#troubleshooting)
13. [FAQ](#faq)

---

## Overview

### What This Module Does

The `localization` module provides centralized string resource management and language handling for the Filmnet app. It:

- **Centralizes all strings** in one location (no scattered strings)
- **Manages multiple languages** (Persian, English, easily extensible)
- **Provides type-safe string keys** (compile-time safety)
- **Handles language switching** with persistence
- **Auto-integrates with theme** for RTL/LTR
- **Works cross-platform** (Android Mobile, Android TV, iOS)

### Key Features

✅ Centralized string resources  
✅ Type-safe string keys (no magic strings)  
✅ Multi-language support (Persian by default, English)  
✅ Language switching with persistence  
✅ Automatic RTL/LTR via theme integration  
✅ Reactive language changes (StateFlow)  
✅ Platform-specific locale detection  
✅ Simple placeholder system ({0}, {1}, etc.)  
✅ Grouped by feature for maintainability  
✅ Easy to add new languages  

### When to Use

Use this module when you need to:
- Display user-facing text
- Switch app language
- Get localized strings
- Add new features with strings
- Support multiple languages

---

## Module Structure

```
localization/
├── build.gradle.kts
└── src/
    ├── commonMain/kotlin/ir/filmnet/localization/
    │   ├── Language.kt                       # Supported languages enum
    │   ├── StringKey.kt                      # Type-safe string keys
    │   ├── StringResources.kt                # String accessor
    │   ├── resources/                        # ← Language files directory
    │   │   ├── EnglishStrings.kt            # English strings (~80 lines)
    │   │   └── PersianStrings.kt            # Persian strings (~80 lines)
    │   ├── LanguageManager.kt                # Language manager interface
    │   ├── LanguageManagerImpl.kt            # Implementation
    │   ├── LanguagePreferences.kt            # expect - Persistence
    │   ├── PlatformLocaleDetector.kt         # expect - OS detection
    │   └── di/
    │       ├── LocalizationModule.kt         # Koin module
    │       └── LocalizationThemeIntegration.kt  # Theme integration helpers
    │
    ├── androidMain/kotlin/ir/filmnet/localization/
    │   ├── LanguagePreferences.android.kt    # SharedPreferences
    │   ├── PlatformLocaleDetector.android.kt # Android config
    │   └── di/
    │       └── AndroidLocalizationModule.kt  # Android DI
    │
    └── iosMain/kotlin/ir/filmnet/localization/
        ├── LanguagePreferences.ios.kt        # UserDefaults
        ├── PlatformLocaleDetector.ios.kt     # iOS NSLocale
        └── di/
            └── IosLocalizationModule.kt      # iOS DI
```

### File Responsibilities

| File | Purpose | Lines | Platform |
|------|---------|-------|----------|
| `Language.kt` | Supported languages enum | ~45 | Common |
| `StringKey.kt` | Type-safe string keys | ~150 | Common |
| `StringResources.kt` | String accessor | ~60 | Common |
| `resources/EnglishStrings.kt` | English translations | ~80 | Common |
| `resources/PersianStrings.kt` | Persian translations | ~80 | Common |
| `LanguageManager.kt` | Manager interface | ~90 | Common |
| `LanguageManagerImpl.kt` | Core implementation | ~80 | Common |
| `LanguagePreferences.kt` | Persistence interface | ~20 | Common (expect) |
| `PlatformLocaleDetector.kt` | Detection interface | ~25 | Common (expect) |
| `LanguagePreferences.android.kt` | Android persistence | ~35 | Android |
| `PlatformLocaleDetector.android.kt` | Android detection | ~55 | Android |
| `LanguagePreferences.ios.kt` | iOS persistence | ~30 | iOS |
| `PlatformLocaleDetector.ios.kt` | iOS detection | ~50 | iOS |
| `LocalizationModule.kt` | Koin module | ~30 | Common |
| `AndroidLocalizationModule.kt` | Android DI | ~20 | Android |
| `IosLocalizationModule.kt` | iOS DI | ~20 | iOS |

---

## Core Components

### 1. Language Enum

**Purpose:** Defines supported languages with metadata

**Properties:**
```kotlin
enum class Language(
    val code: String,        // ISO 639-1 code
    val displayName: String, // English name
    val nativeName: String,  // Native name
    val isRtl: Boolean       // RTL or LTR
)
```

**Values:**
- `PERSIAN`: code="fa", RTL, DEFAULT
- `ENGLISH`: code="en", LTR

**Methods:**
- `fromCode(code: String): Language` - Find by code, returns DEFAULT if not found
- `supportedCodes(): List<String>` - All supported codes

**Edge Cases:**
- **Unknown code**: Returns `PERSIAN` (DEFAULT)
- **Null code**: Would crash (type-safe) - handle at call site
- **Case sensitivity**: `fromCode()` is case-insensitive ("EN" == "en")
- **Empty string**: Returns `PERSIAN` (DEFAULT)

---

### 2. StringKey Sealed Class

**Purpose:** Type-safe keys for all strings in the app

**Structure:**
```kotlin
sealed class StringKey(val key: String) {
    sealed class Common(key: String) : StringKey(key)
    sealed class Home(key: String) : StringKey(key)
    sealed class Settings(key: String) : StringKey(key)
    sealed class Error(key: String) : StringKey(key)
    sealed class Player(key: String) : StringKey(key)
    sealed class ContentDetails(key: String) : StringKey(key)
}
```

**Example Keys:**
- `StringKey.Common.AppName`
- `StringKey.Home.Title`
- `StringKey.Settings.Language`
- `StringKey.Error.NetworkError`

**Edge Cases:**
- **Key not in resources**: Returns the key string itself (fallback)
- **Duplicate keys**: Compile error (sealed class enforces uniqueness)
- **Wrong category**: Compile-time safe (can't use wrong StringKey type)

---

### 3. StringResources Object

**Purpose:** Access localized strings by language and key

**Functions:**

#### `getString(language: Language, key: StringKey): String`
- **Returns:** Localized string or key if not found
- **Thread-safe:** Yes (reads from immutable maps)
- **Edge cases:**
  - Key missing: Returns `key.key` (the string representation)
  - Language missing: Shouldn't happen (exhaustive when)
  - Null language: Compile error (type-safe)

#### `getFormattedString(language: Language, key: StringKey, vararg args: Any): String`
- **Purpose:** Replace {0}, {1}, {2}, etc. with arguments
- **Example:** `"Hello {0}, you have {1} messages"` with ("John", 5) → "Hello John, you have 5 messages"
- **Thread-safe:** Yes
- **Edge cases:**
  - More args than placeholders: Extra args ignored
  - Fewer args than placeholders: Placeholders remain unreplaced ("{2}")
  - Args order matters: Must match placeholder numbers
  - Non-string args: Automatically converted via `toString()`

---

### 4. LanguageManager Interface

**Purpose:** Public API for language management

**Properties:**

#### `currentLanguage: StateFlow<Language>`
- **Type:** Read-only StateFlow
- **Purpose:** Reactive current language
- **Initial value:** Default (Persian) or saved preference
- **Updates:** When language changes via any setter
- **Thread-safe:** Yes

#### `systemLanguage: StateFlow<Language>`
- **Type:** Read-only StateFlow
- **Purpose:** OS/system language
- **Updates:** When OS language changes (if observer enabled)
- **Edge case:** May differ from `currentLanguage` if user chose different language

**Functions:**

#### `suspend fun setLanguage(language: Language)`
- **Purpose:** Change app language
- **Persistence:** Automatic
- **Side effects:** Triggers theme integration (RTL/LTR update)
- **Thread-safe:** Yes
- **Edge cases:**
  - Setting same language: No-op, but still persists
  - Rapid changes: Last call wins
  - Before initialization: Works, will be saved

#### `suspend fun useSystemLanguage()`
- **Purpose:** Set app language to match OS
- **Behavior:** Reads `systemLanguage` flow, sets to that
- **Edge case:** System language not supported → Falls back to default (Persian)

#### `fun getString(key: StringKey): String`
- **Purpose:** Get string in current language (convenience)
- **Thread-safe:** Yes (reads current value of flow)
- **Edge case:** Called before initialization → Uses default language

#### `fun getFormattedString(key: StringKey, vararg args: Any): String`
- **Purpose:** Get formatted string in current language
- **Thread-safe:** Yes
- **Edge cases:** Same as `StringResources.getFormattedString()`

#### `fun getSupportedLanguages(): List<Language>`
- **Returns:** All supported languages
- **Always returns:** Non-empty list (at least Persian, English)

#### `suspend fun resetToDefault()`
- **Purpose:** Reset to Persian language
- **Clears:** Any custom language preference
- **Side effect:** Updates theme to RTL

---

## Setup & Initialization

### Android Setup

#### 1. Add Dependencies

```kotlin
dependencies {
    implementation(projects.localization)
    implementation(libs.koin.android)
}
```

#### 2. Initialize Koin

```kotlin
class FilmnetApp : Application() {
    override fun onCreate() {
        super.onCreate()

        startKoin {
            androidContext(this@FilmnetApp)
            modules(
                androidLocalizationModule,  // Platform
                localizationModule,         // Core
                androidThemeModule,
                themeModule,
                // ... other modules
            )
        }

        lifecycleScope.launch {
            val languageManager = get<LanguageManager>()
            val themeManager = get<ThemeManager>()

            // Initialize
            languageManager.initializeLanguage()
            themeManager.initializeTheme()

            // Wire together
            observeLanguageChanges(languageManager, lifecycleScope) { language ->
                themeManager.updateForLanguage(language.code)
            }
        }
    }
}
```

**Edge Cases:**
- **Module order matters**: Load platform module before core
- **initializeLanguage() not called**: Uses defaults, no saved prefs
- **Integration not wired**: Language changes won't update RTL/LTR

#### 3. Handle Configuration Changes (Optional)

```kotlin
override fun onConfigurationChanged(newConfig: Configuration) {
    super.onConfigurationChanged(newConfig)
    get<PlatformLocaleDetector>().onConfigurationChanged(newConfig)
}
```

**Why:** Detects when user changes OS language

---

### iOS Setup

```swift
func initKoin() {
    startKoin {
        modules(
            iosLocalizationModule,
            localizationModule,
            iosThemeModule,
            themeModule,
            // ... other modules
        )
    }
}

@main
struct FilmnetApp: App {
    init() {
        KoinInitKt.doInitKoin()
        
        Task {
            let languageManager = KoinKt.get(objCClass: LanguageManager.self) as! LanguageManager
            let themeManager = KoinKt.get(objCClass: ThemeManager.self) as! ThemeManager
            
            try? await LocalizationModuleKt.initializeLanguage(languageManager)
            try? await ThemeModuleKt.initializeTheme(themeManager)
            
            // Wire together
            LocalizationThemeIntegrationKt.observeLanguageChanges(
                languageManager: languageManager,
                scope: ...,
                onLanguageChanged: { language in
                    try? await themeManager.updateForLanguage(languageCode: language.code)
                }
            )
        }
    }
}
```

---

## String Management

### File Organization

**Strings are split by language for maintainability:**

```
localization/resources/
├── EnglishStrings.kt    # All English strings
└── PersianStrings.kt    # All Persian strings
```

**Why split?**
- ✅ Each file ~80 lines (manageable)
- ✅ Easy to add new language (just add file)
- ✅ Translators can work independently
- ✅ Clear separation of concerns

### Adding New Strings

**Step 1:** Add string key in `StringKey.kt`

```kotlin
sealed class YourFeature(key: String) : StringKey(key) {
    data object Title : YourFeature("your_feature_title")
    data object Description : YourFeature("your_feature_description")
}
```

**Step 2:** Add strings in ALL language files

In `resources/EnglishStrings.kt`:
```kotlin
"your_feature_title" to "Your Feature Title",
"your_feature_description" to "Description here",
```

In `resources/PersianStrings.kt`:
```kotlin
"your_feature_title" to "عنوان ویژگی شما",
"your_feature_description" to "توضیحات اینجا",
```

**Step 3:** Use in code

```kotlin
languageManager.getString(StringKey.YourFeature.Title)
```

**Edge Cases:**
- **Forgetting to add to one language**: Returns key string for that language
- **Typo in key string**: Compile error if using StringKey (type-safe)
- **Key mismatch between files**: String shows in one language, not other

---

## Adding New Languages

### Step 1: Add to Language Enum

```kotlin
enum class Language(...) {
    PERSIAN(...),
    ENGLISH(...),
    
    // Add new language
    ARABIC(
        code = "ar",
        displayName = "Arabic",
        nativeName = "العربية",
        isRtl = true
    )
}
```

### Step 2: Create String Resource File

Create `resources/ArabicStrings.kt`:
```kotlin
package ir.filmnet.localization.resources

internal val arabicStrings = mapOf(
    "app_name" to "فيلمنت",
    // ... copy all keys from English/Persian and translate
)
```

### Step 3: Update StringResources

In `StringResources.kt`:
```kotlin
import ir.filmnet.localization.resources.arabicStrings  // Add import

fun getString(language: Language, key: StringKey): String {
    val strings = when (language) {
        Language.PERSIAN -> persianStrings
        Language.ENGLISH -> englishStrings
        Language.ARABIC -> arabicStrings  // Add case
    }
    return strings[key.key] ?: key.key
}
```

**Edge Cases:**
- **Missing strings in new language**: Falls back to key string
- **Incomplete translation**: App works, shows keys for missing strings
- **Wrong character encoding**: Ensure UTF-8 in source files

---

## Usage Examples

### Basic Usage

```kotlin
val languageManager: LanguageManager = get()

// Get string
val title = languageManager.getString(StringKey.Home.Title)

// Get formatted string
val welcome = languageManager.getFormattedString(
    StringKey.Home.Welcome,  // "Welcome {0}!"
    "John"
) // → "Welcome John!"
```

### In Composables

```kotlin
@Composable
fun HomeScreen(languageManager: LanguageManager = koinInject()) {
    val currentLanguage by languageManager.currentLanguage.collectAsState()
    
    // Strings automatically update when language changes!
    Text(languageManager.getString(StringKey.Home.Title))
    
    Button(onClick = { /* ... */ }) {
        Text(languageManager.getString(StringKey.Common.Ok))
    }
}
```

### Change Language

```kotlin
// Switch to English
languageManager.setLanguage(Language.ENGLISH)

// Switch to Persian
languageManager.setLanguage(Language.PERSIAN)

// Use system language
languageManager.useSystemLanguage()

// Reset to default (Persian)
languageManager.resetToDefault()
```

### Language Selector UI

```kotlin
@Composable
fun LanguageSelector(languageManager: LanguageManager = koinInject()) {
    val currentLanguage by languageManager.currentLanguage.collectAsState()
    val scope = rememberCoroutineScope()
    
    Column {
        languageManager.getSupportedLanguages().forEach { language ->
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .clickable {
                        scope.launch {
                            languageManager.setLanguage(language)
                        }
                    }
                    .padding(16.dp)
            ) {
                RadioButton(
                    selected = currentLanguage == language,
                    onClick = null
                )
                Spacer(Modifier.width(8.dp))
                Text(language.nativeName)  // "English" or "فارسی"
            }
        }
    }
}
```

---

## Platform-Specific Implementation

### Android

**Persistence:**
- Storage: SharedPreferences
- File: `"filmnet_language_prefs"`
- Key: `"app_language"`
- Format: Language code string ("en", "fa")

**Detection:**
- Method: `ConfigurationCompat.getLocales()`
- Fallback: `Locale.getDefault()`
- Update trigger: `onConfigurationChanged()`

**Edge Cases:**
- SharedPreferences corrupted: Returns null, uses default
- Empty locale list: Uses `Locale.getDefault()`
- Unsupported system language: Falls back to Persian

### iOS

**Persistence:**
- Storage: UserDefaults
- Key: `"filmnet_app_language"`
- Format: Language code string

**Detection:**
- Method: `NSLocale.currentLocale.languageCode`
- Fallback: "en" if null
- Update trigger: Manual notification observer (not implemented)

**Edge Cases:**
- UserDefaults sync fails: May not persist
- Language code null: Falls back to "en"
- Unsupported language: Falls back to Persian

---

## Edge Cases & Gray Areas

### 1. First Launch - Language Detection

**Scenario:** User launches app first time

**Behavior:**
1. No saved language
2. Detect system language
3. If supported → use it
4. If not supported → use Persian (default)
5. Save choice

**Edge Cases:**
- System reports "en-US" → Normalized to "en"
- System reports unsupported "zh" → Falls back to "fa"

---

### 2. Missing String Keys

**Scenario:** Developer forgets to add string for a language

**Behavior:**
- `getString()` returns `key.key` (string representation)
- Example: Missing "home_title" returns "home_title"
- No crash, no exception
- Visible to user (debugging aid)

**Prevention:** Code reviews, automated tests

---

### 3. Placeholder Mismatches

**Scenario:** String has {0}{1} but only one arg provided

**Behavior:**
- {0} replaced correctly
- {1} remains as "{1}" in output
- No crash

**Example:**
```kotlin
// String: "Hello {0}, you have {1} messages"
getFormattedString(key, "John")
// Output: "Hello John, you have {1} messages"
```

---

### 4. Concurrent Language Changes

**Scenario:** Multiple coroutines change language simultaneously

**Behavior:**
- All changes atomic (StateFlow.update)
- Last write wins
- All writes persisted (last one remains)
- No crashes or corruption

---

### 5. Language Change During String Retrieval

**Scenario:** Language changes while `getString()` executing

**Behavior:**
- `getString()` reads current snapshot
- May get old or new language (race condition)
- Consistent within single call
- Next call gets new language

**Impact:** Minimal - UI will recompose on StateFlow update

---

### 6. System Language Not Supported

**Scenario:** User's OS language is French, app only has Persian/English

**Behavior:**
- `systemLanguage` flow emits `Language.PERSIAN` (default)
- `useSystemLanguage()` sets to Persian
- User can manually choose English

**Future:** Add more languages to support more users

---

### 7. String Longer Than Expected

**Scenario:** Translated string much longer than original

**Behavior:**
- String returns as-is (no truncation)
- UI may overflow or wrap
- Platform-specific UI handles this

**Mitigation:** Design UI with text length flexibility

---

### 8. Language Change in Background

**Scenario:** User changes OS language while app in background

**Behavior:**
- Android: Detected on resume (if `onConfigurationChanged()` set up)
- iOS: Not detected automatically (requires notification observer)
- App language unchanged until manual refresh

**Workaround:** User can change in-app settings

---

### 9. Persistence Failure

**Scenario:** SharedPreferences/UserDefaults write fails

**Behavior:**
- Language updates in memory (StateFlow emits)
- UI shows new language
- After restart → reverts to previous language

**Detection:** Silent failure (no exception)

---

### 10. LanguageManager Before Initialization

**Scenario:** `getString()` called before `initializeLanguage()`

**Behavior:**
- Works fine
- Uses default language (Persian)
- No crash

**When initialized later:** Loads saved preference, updates StateFlow

---

## Integration with Other Modules

### Integration with Theme Module

**Purpose:** Auto-update RTL/LTR when language changes

**Setup:**
```kotlin
observeLanguageChanges(
    languageManager = get(),
    scope = lifecycleScope
) { language ->
    get<ThemeManager>().updateForLanguage(language.code)
}
```

**Behavior:**
- Language changes → Theme direction updates
- Persian → RTL
- English → LTR
- User can still override manually

**Edge Cases:**
- Language change before theme initialized: Works, direction updated
- Theme manager not available: Crash - check Koin setup
- Manual direction override after language change: Manual override lost

---

## Troubleshooting

### Problem: Strings showing as keys ("home_title")

**Causes:**
1. String not added to resources file
2. Wrong language file
3. Typo in key string

**Solutions:**
1. Add string to both English and Persian files
2. Check correct language file edited
3. Verify key matches between StringKey and resources

---

### Problem: Language not persisting

**Causes:**
1. `initializeLanguage()` not called
2. Persistence write failure
3. Koin modules not loaded

**Solutions:**
1. Call in `Application.onCreate()` / `App.init()`
2. Check file permissions
3. Verify module load order

---

### Problem: RTL not updating after language change

**Causes:**
1. Theme integration not set up
2. ThemeManager not observing language changes
3. UI not observing theme StateFlow

**Solutions:**
1. Wire `observeLanguageChanges()` in App init
2. Check ThemeManager is initialized
3. Ensure UI collects `currentTheme` flow

---

### Problem: System language detection wrong

**Causes:**
1. Locale detection returning unexpected value
2. Language normalization issue
3. Platform-specific quirks

**Solutions:**
1. Log system language code, verify expected
2. Check `Language.fromCode()` logic
3. Handle edge case in platform detector

---

## FAQ

**Q: Can I have different strings for same key in different contexts?**  
A: No, keys are global. Use different keys for different contexts (e.g., `Settings.Title` vs `Home.Title`).

**Q: How do I handle plurals?**  
A: Currently not supported. Use separate keys or pass count as parameter with custom logic.

**Q: Can I load strings from server?**  
A: Not built-in. Would need custom implementation wrapping StringResources.

**Q: What about right-to-left text in English?**  
A: Layout direction is per-language, not per-string. Entire UI flips.

**Q: How do I test different languages?**  
A: Change language in app, or inject mock `LanguageManager` in tests.

**Q: Can I mix languages in one screen?**  
A: Yes, call `getString(Language.ENGLISH, key)` directly on StringResources.

**Q: How do I handle language-specific formatting (dates, numbers)?**  
A: Not in this module. Use platform formatters (DateFormat, NumberFormat).

**Q: What's performance of getString()?**  
A: Very fast - simple map lookup. No file I/O.

**Q: Can I add strings dynamically at runtime?**  
A: No, strings are compile-time constants. For dynamic content, fetch from API.

**Q: How do I know if a language is RTL?**  
A: Check `language.isRtl` property.

---

**Last Updated:** 2025-01-27  
**Version:** 1.0  
**Author:** Filmnet Development Team  
**Completeness:** Super Complete ✅
