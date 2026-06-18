---
tags:
  - filmnet
  - mobile
aliases:
  - "QUICK START"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: localization
source_repo: filmnet-kmp
source_path: docs/localization/QUICK_START.md
source_sha: b690c198f316dd12604bc3dc0ba6b69bc04a0397cbbe53e938f361dca5d63921
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Localization Quick Start 🚀

Get up and running with centralized strings and language management in 5 minutes!

## TL;DR

✅ **All strings centralized** in one place  
✅ **Type-safe string keys** (no magic strings)  
✅ **Persian by default** (with English support) 🇮🇷  
✅ **Auto RTL/LTR** based on language  
✅ **Built and verified** for Android Mobile, Android TV, and iOS  

## 1. Add Koin Modules (5 lines)

### Android

```kotlin
// In Application class
startKoin {
    androidContext(this@FilmnetApp)
    modules(
        androidThemeModule,
        themeModule,
        androidLocalizationModule,  // ← Add this
        localizationModule,         // ← Add this
        // ... other modules
    )
}

// Initialize on startup
lifecycleScope.launch {
    val languageManager = get<LanguageManager>()
    val themeManager = get<ThemeManager>()
    
    languageManager.initializeLanguage()
    themeManager.initializeTheme()
    
    // Wire them together for auto RTL/LTR
    observeLanguageChanges(languageManager, lifecycleScope) { language ->
        themeManager.updateForLanguage(language.code)
    }
}
```

### iOS

```kotlin
// In iOS init
startKoin {
    modules(
        iosThemeModule,
        themeModule,
        iosLocalizationModule,  // ← Add this
        localizationModule,     // ← Add this
        // ... other modules
    )
}
```

## 2. Use Strings in Your Code

### In Composables (Android)

```kotlin
@Composable
fun HomeScreen(languageManager: LanguageManager = koinInject()) {
    Text(languageManager.getString(StringKey.Home.Title))
    
    Button(onClick = { /* ... */ }) {
        Text(languageManager.getString(StringKey.Common.Ok))
    }
}
```

### In ViewModels

```kotlin
class HomeViewModel(
    private val languageManager: LanguageManager
) : ViewModel() {
    
    fun getTitle() = languageManager.getString(StringKey.Home.Title)
    
    fun getWelcome(name: String) = languageManager.getFormattedString(
        StringKey.Home.Welcome,  // "Welcome {0}!"
        name
    )
}
```

## 3. Change Language (Optional)

```kotlin
val languageManager: LanguageManager = get()

// Switch to English
languageManager.setLanguage(Language.ENGLISH)

// Switch to Persian
languageManager.setLanguage(Language.PERSIAN)

// Current language (reactive)
val currentLanguage by languageManager.currentLanguage.collectAsState()
```

## What You Get

### On First Launch
- ✅ Persian language (or system language if supported)
- ✅ RTL layout for Persian
- ✅ All strings loaded
- ✅ Preferences saved automatically

### Features
- 🌍 **Multi-language**: Easy to add more languages
- 🔑 **Type-safe**: No magic strings, compile-time safety
- 💾 **Persistent**: Remembers user's language choice
- 🔄 **Reactive**: Strings auto-update when language changes
- 🧭 **RTL/LTR**: Automatic layout direction
- 📱 **Cross-platform**: Android & iOS

## Available String Keys

```kotlin
// Common strings
StringKey.Common.AppName
StringKey.Common.Ok
StringKey.Common.Cancel
StringKey.Common.Loading
StringKey.Common.Error

// Home screen
StringKey.Home.Title
StringKey.Home.Welcome
StringKey.Home.FeaturedMovies

// Settings
StringKey.Settings.Title
StringKey.Settings.Language
StringKey.Settings.Theme

// Errors
StringKey.Error.NetworkError
StringKey.Error.NoConnection

// Player
StringKey.Player.Play
StringKey.Player.Pause
StringKey.Player.Volume

// Content Details
StringKey.ContentDetails.WatchNow
StringKey.ContentDetails.AddToList
```

See `localization/src/commonMain/kotlin/ir/filmnet/localization/StringKey.kt` for all keys.

## Adding New Strings

### 1. Add String Key

```kotlin
// In StringKey.kt
sealed class YourFeature(key: String) : StringKey(key) {
    data object Title : YourFeature("your_feature_title")
}
```

### 2. Add Strings for All Languages

```kotlin
// In StringResources.kt - English
"your_feature_title" to "Your Feature"

// In StringResources.kt - Persian
"your_feature_title" to "ویژگی شما"
```

### 3. Use It

```kotlin
languageManager.getString(StringKey.YourFeature.Title)
```

## Language Selector Example

```kotlin
@Composable
fun LanguageSelector(languageManager: LanguageManager = koinInject()) {
    val currentLanguage by languageManager.currentLanguage.collectAsState()
    val scope = rememberCoroutineScope()
    
    Column {
        Language.entries.forEach { language ->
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

## File Locations

**Infrastructure (shared code)**:
- `localization/` - The new module
- `localization/src/commonMain/kotlin/ir/filmnet/localization/StringKey.kt` - Add string keys here
- `localization/src/commonMain/kotlin/ir/filmnet/localization/StringResources.kt` - Add strings here

**Documentation**:
- `docs/localization/LOCALIZATION_GUIDE.md` - Full guide
- `docs/localization/QUICK_START.md` - This file
- `docs/localization/INTEGRATION_EXAMPLE.md` - Full integration example

## Next Steps

1. ✅ **You're done!** Strings are centralized and language management is ready
2. 📖 Check `LOCALIZATION_GUIDE.md` for full API
3. 🌍 Add more languages when needed
4. 🎨 See how language auto-updates RTL/LTR via ThemeManager

---

**Need help?** Check the full guide: `LOCALIZATION_GUIDE.md`

**Last Updated**: 2025-01-27
