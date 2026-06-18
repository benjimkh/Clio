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
topic: theme
source_repo: filmnet-kmp
source_path: docs/theme/QUICK_START.md
source_sha: d427e31856dad018918826db8e1e2e3b0f54db0fe9e2ab1389758b2f1e607e92
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Theme Manager Quick Start 🚀

Get up and running with Filmnet theme system in 5 minutes!

## TL;DR

✅ **Dark mode by default** 🌙  
✅ **RTL by default** (LTR for English) 🇮🇷  
✅ **Future-ready** for custom palettes and system colors  
✅ **Built and verified** for Android Mobile, Android TV, and iOS  

## 1. Add Koin Modules (5 lines of code)

### Android (Mobile & TV)

```kotlin
// In your Application class
startKoin {
    androidContext(this@FilmnetApp)
    modules(
        androidThemeModule,  // ← Add this
        themeModule,         // ← Add this
        // ... your other modules
    )
}

// Initialize on startup
lifecycleScope.launch {
    get<ThemeManager>().initializeTheme()
}
```

### iOS

```kotlin
// In your iOS init code
startKoin {
    modules(
        iosThemeModule,   // ← Add this
        themeModule,      // ← Add this
        // ... your other modules
    )
}

// Initialize on startup
Task {
    try? await ThemeModuleKt.initializeTheme(get() as ThemeManager)
}
```

## 2. Wrap Your App UI

### Android Compose

```kotlin
@Composable
fun FilmnetTheme(
    themeManager: ThemeManager = koinInject(),
    content: @Composable () -> Unit
) {
    val appTheme by themeManager.currentTheme.collectAsState()
    val isSystemDark = isSystemInDarkTheme()
    
    val layoutDirection = when (appTheme.layoutDirection) {
        LayoutDirection.LTR -> ComposeLayoutDirection.Ltr
        LayoutDirection.RTL -> ComposeLayoutDirection.Rtl
    }
    
    CompositionLocalProvider(LocalLayoutDirection provides layoutDirection) {
        MaterialTheme(
            colorScheme = if (appTheme.isDark(isSystemDark)) darkColorScheme() else lightColorScheme(),
            content = content
        )
    }
}

// Usage
setContent {
    FilmnetTheme {  // ← That's it!
        YourApp()
    }
}
```

### iOS SwiftUI

```swift
ContentView()
    .preferredColorScheme(themeObserver.colorScheme)
    .environment(\.layoutDirection, themeObserver.layoutDirection)
```

## 3. Change Theme (Optional)

```kotlin
val themeManager: ThemeManager = get()

// Toggle dark/light
themeManager.setThemeMode(ThemeMode.LIGHT)

// Change language (auto-updates RTL/LTR)
themeManager.updateForLanguage("en")  // English → LTR
themeManager.updateForLanguage("fa")  // Farsi → RTL
```

## What You Get

### On First Launch
- ✅ Dark mode (ThemeMode.DARK)
- ✅ RTL layout (unless system language is English)
- ✅ Theme preferences saved automatically

### Features
- 🔄 **System theme**: Follow OS dark/light mode
- 🌍 **Language-aware**: Auto RTL/LTR based on language
- 💾 **Persistent**: Remembers user's theme choice
- 🎨 **Future-ready**: Built for custom palettes
- 📱 **Cross-platform**: Works on Android & iOS

## File Locations

**Infrastructure (shared code)**:
- `theme/` - The new module we created

**App Integration (your code)**:
- Android: Create `ui/theme/FilmnetTheme.kt` in your app module
- iOS: Create SwiftUI theme observer

**Documentation**:
- `docs/theme/THEME_MANAGER_GUIDE.md` - Full API reference
- `docs/theme/COMPOSE_INTEGRATION.md` - Compose examples
- `docs/theme/QUICK_START.md` - This file

## Next Steps

1. ✅ **You're done!** The app now launches in dark mode with RTL by default
2. 📖 Check `COMPOSE_INTEGRATION.md` for full Compose theme setup
3. 🎨 When ready, implement custom color palettes
4. 🌈 Enable Material You dynamic colors when needed

## Testing

Test both RTL and LTR:

```kotlin
// In settings screen
ThemeManager.setLayoutDirection(LayoutDirection.RTL)
ThemeManager.setLayoutDirection(LayoutDirection.LTR)
```

Look for these visual changes:
- Text alignment (right vs left)
- Icon positions (arrow directions)
- Row order (reversed in RTL)
- Padding/margins (mirrored)

## Troubleshooting

**Theme not applying?**
→ Make sure you called `initializeTheme()` on app startup

**RTL not working?**
→ Check that you're providing `LocalLayoutDirection` in Compose

**Theme not persisting?**
→ Verify Koin modules are loaded in correct order

---

**Need help?** Check the full guides:
- `THEME_MANAGER_GUIDE.md` - Complete API documentation
- `COMPOSE_INTEGRATION.md` - Full Compose integration examples

**Last Updated**: 2025-01-27
