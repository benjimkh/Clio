---
tags:
  - filmnet
  - mobile
  - localization
categories:
  - teams
  - mobile
  - localization
aliases:
  - "LOCALIZATION GUIDE"
created: 2026-06-14
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: localization
source_repo: filmnet-kmp
source_path: docs/localization/LOCALIZATION_GUIDE.md
source_sha: a4176271fc56ca9aa4aa04d3721100deef65ee01536aa1b568183a8b15818b84
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Localization & String Management Guide 🌍

Complete guide to the Filmnet localization system with centralized string resources and language management.

## Overview

The localization system provides:
- ✅ **Centralized string resources** (all strings in one place)
- ✅ **Multi-language support** (Persian & English by default)
- ✅ **Language switching** with persistence
- ✅ **Automatic RTL/LTR** via ThemeManager integration
- ✅ **Type-safe string keys** (no magic strings)
- ✅ **Reactive state management** with StateFlow
- ✅ **Cross-platform** (Android Mobile, Android TV, iOS)

## Module Structure

```
localization/
├── src/
│   ├── commonMain/kotlin/ir/filmnet/localization/
│   │   ├── Language.kt                        # Supported languages enum
│   │   ├── StringKey.kt                       # Type-safe string keys
│   │   ├── StringResources.kt                 # Centralized strings
│   │   ├── LanguageManager.kt                 # Language manager interface
│   │   ├── LanguageManagerImpl.kt             # Implementation
│   │   ├── LanguagePreferences.kt             # expect - Persistence
│   │   ├── PlatformLocaleDetector.kt          # expect - OS detection
│   │   └── di/
│   │       ├── LocalizationModule.kt          # Koin module
│   │       └── LocalizationThemeIntegration.kt # Theme integration
│   │
│   ├── androidMain/kotlin/ir/filmnet/localization/
│   │   ├── LanguagePreferences.android.kt     # SharedPreferences
│   │   ├── PlatformLocaleDetector.android.kt  # Android config
│   │   └── di/AndroidLocalizationModule.kt    # Android DI
│   │
│   └── iosMain/kotlin/ir/filmnet/localization/
│       ├── LanguagePreferences.ios.kt         # UserDefaults
│       ├── PlatformLocaleDetector.ios.kt      # iOS NSLocale
│       └── di/IosLocalizationModule.kt        # iOS DI
```

## Setup

### 1. Android Setup (Mobile & TV)

```kotlin
// In your Application class
class FilmnetApp : Application() {
    override fun onCreate() {
        super.onCreate()

        startKoin {
            androidContext(this@FilmnetApp)
            modules(
                networkModule,
                androidThemeModule,
                themeModule,
                androidLocalizationModule,  // ← Add this
                localizationModule,         // ← Add this
                // ... other modules
            )
        }

        // Initialize language and theme
        lifecycleScope.launch {
            val languageManager = get<LanguageManager>()
            val themeManager = get<ThemeManager>()
            
            // Initialize both
            languageManager.initializeLanguage()
            themeManager.initializeTheme()
            
            // Wire them together (language changes → RTL/LTR updates)
            observeLanguageChanges(
                languageManager = languageManager,
                scope = lifecycleScope
            ) { language ->
                themeManager.updateForLanguage(language.code)
            }
        }
    }
}
```

### 2. iOS Setup

```swift
// In your App initialization
import Shared

@main
struct FilmnetApp: App {
    init() {
        KoinInitKt.doInitKoin()
        
        // Initialize language and theme
        Task {
            let languageManager = get() as LanguageManager
            let themeManager = get() as ThemeManager
            
            try? await LocalizationModuleKt.initializeLanguage(languageManager)
            try? await ThemeModuleKt.initializeTheme(themeManager)
            
            // Wire them together
            LocalizationThemeIntegrationKt.observeLanguageChanges(
                languageManager: languageManager,
                scope: ..., // Your scope
                onLanguageChanged: { language in
                    try? await themeManager.updateForLanguage(languageCode: language.code)
                }
            )
        }
    }
    
    var body: some Scene {
        WindowGroup {
            ContentView()
        }
    }
}

// In KoinInit.kt (shared iOS code)
fun doInitKoin() {
    startKoin {
        modules(
            networkModule,
            iosThemeModule,
            themeModule,
            iosLocalizationModule,  // ← Add this
            localizationModule,     // ← Add this
            // ... other modules
        )
    }
}
```

## Adding New Strings

### Step 1: Add String Key

```kotlin
// localization/src/commonMain/kotlin/ir/filmnet/localization/StringKey.kt

sealed class StringKey(val key: String) {
    
    // ... existing keys ...
    
    // Add your new feature's keys
    sealed class YourFeature(key: String) : StringKey(key) {
        data object Title : YourFeature("your_feature_title")
        data object Description : YourFeature("your_feature_description")
        data object Action : YourFeature("your_feature_action")
    }
}
```

### Step 2: Add Strings for All Languages

```kotlin
// localization/src/commonMain/kotlin/ir/filmnet/localization/StringResources.kt

object StringResources {
    
    // English strings
    private val englishStrings = mapOf(
        // ... existing strings ...
        
        // Your feature
        "your_feature_title" to "Your Feature Title",
        "your_feature_description" to "This is what it does",
        "your_feature_action" to "Click Here"
    )

    // Persian strings  
    private val persianStrings = mapOf(
        // ... existing strings ...
        
        // Your feature
        "your_feature_title" to "عنوان ویژگی شما",
        "your_feature_description" to "این کاری که انجام می‌دهد",
        "your_feature_action" to "اینجا کلیک کنید"
    )
}
```

## Using Strings in Code

### In ViewModels

```kotlin
class MyViewModel(
    private val languageManager: LanguageManager
) : ViewModel() {
    
    fun getTitle(): String {
        return languageManager.getString(StringKey.YourFeature.Title)
    }
    
    fun getDescription(): String {
        return languageManager.getString(StringKey.YourFeature.Description)
    }
    
    // With placeholders
    fun getWelcomeMessage(name: String, count: Int): String {
        // Add string with placeholders: "Hello {0}, you have {1} messages"
        return languageManager.getFormattedString(
            StringKey.YourFeature.Welcome,
            name,
            count
        )
    }
}
```

**Placeholders:** Use only `{0}`, `{1}`, … in `EnglishStrings` / `PersianStrings`, and format via `getFormattedString`. Do not use `%s`, `%1$s`, `%@`, or `%d` in those maps: they are invalid for this API, and using `String(format:)` on iOS with those strings crashes. `StringResources` validates maps at load time and fails fast if printf-style tokens appear.

### In Composables (Android)

```kotlin
@Composable
fun YourScreen(languageManager: LanguageManager = koinInject()) {
    val currentLanguage by languageManager.currentLanguage.collectAsState()
    
    // Strings automatically update when language changes!
    Text(text = languageManager.getString(StringKey.YourFeature.Title))
    
    Button(onClick = { /* ... */ }) {
        Text(languageManager.getString(StringKey.YourFeature.Action))
    }
}
```

### Direct Access (Anywhere)

```kotlin
// Get language manager from Koin
val languageManager: LanguageManager = get()

// Get string
val title = languageManager.getString(StringKey.Home.Title)

// Get formatted string
val message = languageManager.getFormattedString(
    StringKey.Error.CustomMessage,
    "Network error",
    5
)
```

## Language Management API

### Change Language

```kotlin
val languageManager: LanguageManager = get()

// Set to English
languageManager.setLanguage(Language.ENGLISH)

// Set to Persian
languageManager.setLanguage(Language.PERSIAN)

// Use system language
languageManager.useSystemLanguage()

// Reset to default (Persian)
languageManager.resetToDefault()
```

### Observe Language Changes

```kotlin
class SettingsViewModel(
    private val languageManager: LanguageManager
) : ViewModel() {
    
    val currentLanguage: StateFlow<Language> = languageManager.currentLanguage
    val systemLanguage: StateFlow<Language> = languageManager.systemLanguage
    
    fun changeLanguage(language: Language) {
        viewModelScope.launch {
            languageManager.setLanguage(language)
        }
    }
}
```

### In UI

```kotlin
@Composable
fun LanguageSelector(languageManager: LanguageManager = koinInject()) {
    val currentLanguage by languageManager.currentLanguage.collectAsState()
    val scope = rememberCoroutineScope()
    
    Row {
        Language.entries.forEach { language ->
            RadioButton(
                selected = currentLanguage == language,
                onClick = {
                    scope.launch {
                        languageManager.setLanguage(language)
                    }
                }
            )
            Text(language.nativeName)
        }
    }
}
```

## Adding New Languages

### Step 1: Add Language to Enum

```kotlin
// localization/src/commonMain/kotlin/ir/filmnet/localization/Language.kt

enum class Language(
    val code: String,
    val displayName: String,
    val nativeName: String,
    val isRtl: Boolean
) {
    PERSIAN(/*...*/),
    ENGLISH(/*...*/),
    
    // Add new language
    ARABIC(
        code = "ar",
        displayName = "Arabic",
        nativeName = "العربية",
        isRtl = true
    ),
    
    FRENCH(
        code = "fr",
        displayName = "French",
        nativeName = "Français",
        isRtl = false
    )
}
```

### Step 2: Add String Resources

```kotlin
// localization/src/commonMain/kotlin/ir/filmnet/localization/StringResources.kt

object StringResources {
    
    private fun getString(language: Language, key: StringKey): String {
        val strings = when (language) {
            Language.PERSIAN -> persianStrings
            Language.ENGLISH -> englishStrings
            Language.ARABIC -> arabicStrings   // ← Add this
            Language.FRENCH -> frenchStrings   // ← Add this
        }
        return strings[key.key] ?: key.key
    }

    // Add new string maps
    private val arabicStrings = mapOf(
        "app_name" to "فيلمنت",
        // ... all other strings in Arabic
    )

    private val frenchStrings = mapOf(
        "app_name" to "Filmnet",
        // ... all other strings in French
    )
}
```

## Integration with ThemeManager

Language changes automatically trigger RTL/LTR updates:

```kotlin
// In Application.onCreate() or similar

observeLanguageChanges(
    languageManager = get(),
    scope = lifecycleScope
) { language ->
    // Automatically updates layout direction based on language
    get<ThemeManager>().updateForLanguage(language.code)
}
```

**RTL Languages:** Persian, Arabic  
**LTR Languages:** English, French, etc.

## String Key Organization

Organize strings by feature/screen for easy maintenance:

```kotlin
sealed class StringKey(val key: String) {
    // Common (used everywhere)
    sealed class Common(key: String) : StringKey(key) {
        data object AppName : Common("app_name")
        data object Ok : Common("ok")
        // ...
    }

    // Home Screen
    sealed class Home(key: String) : StringKey(key) {
        data object Title : Home("home_title")
        data object Welcome : Home("home_welcome")
        // ...
    }

    // Player
    sealed class Player(key: String) : StringKey(key) {
        data object Play : Player("player_play")
        data object Pause : Player("player_pause")
        // Legacy HLS track labels (mai / te / tt) — see docs/player/STREAM_TRACK_LABELS.md
        // AudioTrackDefault, SubtitleEnglishDeaf, SubtitlePersianDeaf
        // ...
    }

    // Settings
    sealed class Settings(key: String) : StringKey(key) {
        data object Title : Settings("settings_title")
        data object Language : Settings("settings_language")
        // ...
    }
}
```

## Best Practices

1. **Always add strings for ALL languages** when adding new features
2. **Use type-safe StringKey** instead of raw strings
3. **Group strings by feature** for easy organization
4. **Test in both RTL and LTR** modes
5. **Use placeholders `{0}, {1}`** for dynamic content
6. **Keep strings short** for mobile screens

**Related:** In-player HLS track labels (`player_audio_track_default`, `player_subtitle_*_deaf`) and content flag copy for deaf subtitles are documented in [docs/player/STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md). Detail flag tokens like `has_deaf_subtitle` use labels in `ContentFlagStaticCatalog.kt` (not `StringKey` today).
7. **Provide context** in string key names (e.g., `ButtonSubmit` not just `Submit`)

## Supported Languages

Currently supported:
- 🇮🇷 **Persian (Farsi)** - Default, RTL
- 🇺🇸 **English** - LTR

Easy to add:
- 🇸🇦 Arabic - RTL
- 🇫🇷 French - LTR
- 🇩🇪 German - LTR
- 🇪🇸 Spanish - LTR
- And any other language!

## Troubleshooting

### Strings not updating after language change
- Ensure you're observing `currentLanguage` StateFlow in UI
- Check that `initializeLanguage()` was called on startup

### Wrong layout direction
- Verify ThemeManager integration is set up
- Check that `observeLanguageChanges` callback is wired correctly

### Missing strings show as keys
- Add the string to ALL language maps
- Check that string key matches in all language maps

---

**Last Updated**: 2025-01-27  
**Version**: 1.0  
**Maintained By**: Filmnet Development Team
