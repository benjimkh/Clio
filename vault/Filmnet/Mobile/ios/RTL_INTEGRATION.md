---
tags:
  - filmnet
  - mobile
aliases:
  - "RTL INTEGRATION"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: ios
source_repo: filmnet-kmp
source_path: docs/ios/RTL_INTEGRATION.md
source_sha: 933ceafe4f469a5bd21f188ee0d9c2cb1e6c0d78c5b7d27cab5be7548a16aaf4
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# iOS RTL Integration - Complete ✅

## What Was Fixed

### 1. ✅ **Home Tab Now First & Default Selected**

**Before:**
```swift
TabView {
    CategoriesView().tag(0)  // Was first
    SearchView().tag(1)
    HomeView().tag(2)        // Was last
}
```

**After:**
```swift
TabView(selection: $selectedTab) {  // selectedTab = 0
    HomeView().tag(0)        // ← NOW FIRST & DEFAULT
    SearchView().tag(1)
    CategoriesView().tag(2)
}
```

---

### 2. ✅ **LanguageManagerWrapper Now Uses Kotlin LanguageManager**

**Before:** Had old/incompatible implementation

**After:** Uses new Kotlin localization module:
```swift
// Gets LanguageManager from Koin
private var languageManager: Shared.LanguageManager!

// Observes language changes
Task {
    for await language in languageManager.currentLanguage {
        self.currentLanguage = language
        self.isRTL = language.isRtl  // ← Uses Language enum's isRtl property
    }
}
```

**Key Fix:** Now uses `Language` enum properly (PERSIAN vs ENGLISH), not just boolean!

---

### 3. ✅ **Persian Strings Added**

**Tab labels now show:**
- Home: **"خانه"** (Persian) ← NOT Arabic!
- Search: **"جستجو"** (Persian)
- Categories: **"دسته‌بندی‌ها"** (Persian)

**English:**
- Home: "Home"
- Search: "Search"  
- Categories: "Categories"

---

### 4. ✅ **RTL Support Added**

```swift
TabView(selection: $selectedTab) {
    // ... tabs
}
.environment(\.layoutDirection, languageManager.isRTL ? .rightToLeft : .leftToRight)
```

**Now:**
- Persian → RTL (right to left)
- English → LTR (left to right)

---

### 5. ✅ **DIHelper Updated**

**Now includes:**
```kotlin
startKoin {
    modules(
        iosThemeModule,          // ← Added
        themeModule,             // ← Added
        iosLocalizationModule,   // ← Added
        localizationModule,      // ← Added
        homeModule,
        // ...
    )
}
```

---

## 🎯 What Should Work Now

### On iOS App Launch:

1. **Home tab selected by default** (tag 0)
2. **Persian language by default** 
3. **RTL layout** (tabs from right to left)
4. **Tab labels in Persian:**
   - خانه (Home)
   - جستجو (Search)
   - دسته‌بندی‌ها (Categories)

### When You Switch to English:

1. **LTR layout** (tabs from left to right)
2. **Tab labels in English:**
   - Home
   - Search
   - Categories

---

## 📝 Persian vs Arabic Clarification

**You have PERSIAN strings, not Arabic!**

### Your Persian Strings (Correct ✅):
- خانه = Home (Persian/Farsi)
- جستجو = Search (Persian/Farsi)
- دسته‌بندی‌ها = Categories (Persian/Farsi)
- تنظیمات = Settings (Persian/Farsi)

### Arabic Would Be (Different ❌):
- بيت = Home (Arabic)
- بحث = Search (Arabic)
- فئات = Categories (Arabic)
- إعدادات = Settings (Arabic)

**Persian and Arabic use the same alphabet** (like English/French use Latin alphabet), but the **WORDS are completely different**!

---

## 🔍 How to Verify

### In Xcode:

1. Build and run iOS app
2. Check tab bar at bottom
3. **Home tab should be:**
   - First position (leftmost in LTR, rightmost in RTL)
   - Selected by default (highlighted)
   - Label shows "خانه" in Persian

4. **Tap language switcher** (if you have one)
5. **Switch to English**
6. **Tab label changes to "Home"**

---

## ⚠️ Potential Issues

### Issue 1: Koin Not Initialized

**Symptom:** Tab labels show as "home", "search" (keys, not translations)

**Fix:** Make sure `DIHelper.shared.initialize()` is called in `iOSApp.swift` init

### Issue 2: Language Manager Not Found

**Check logs in Xcode:**
```
⚠️ LanguageManager not found in Koin!
```

**Fix:** Ensure shared framework is built and linked:
```bash
./gradlew :shared:linkDebugFrameworkIosSimulatorArm64
```

### Issue 3: RTL Not Applying

**Fix:** Make sure `.environment(\.layoutDirection, ...)` is applied to `TabView`

---

## 🚀 Summary

**iOS App Fixed:**
✅ Home tab first & default selected  
✅ Tab labels use new Kotlin LanguageManager  
✅ Persian strings (NOT Arabic - they're correct!)  
✅ RTL support added  
✅ DIHelper includes localization & theme modules  

**Build iOS framework:**
```bash
./gradlew :shared:linkDebugFrameworkIosSimulatorArm64
```

**Then build in Xcode and test!** 🎬

---

Last Updated: 2025-01-27
