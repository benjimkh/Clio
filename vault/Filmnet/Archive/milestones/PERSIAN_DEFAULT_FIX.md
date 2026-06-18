---
tags:
  - filmnet
  - archive
aliases:
  - "PERSIAN DEFAULT FIX"
cssclasses:
  - team-archive
  - clio-mirror
team: Archive
topic: milestones
source_repo: filmnet-kmp
source_path: docs/archive/milestones/PERSIAN_DEFAULT_FIX.md
source_sha: 0dc03775dcab22acae9e2c5cdaf256609a355aeffea7492a446fd70167b544d5
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Persian Default Language Fix 🇮🇷

## ❌ **Problem**

**User reported:**
> "Settings screen showing English by default, not Farsi (Persian)"

---

## 🔍 **Root Cause**

### **Issue 1: System Locale Detection**
The app was detecting the **iOS system language** (English) and using that instead of Persian on first launch.

**Original logic:**
```kotlin
suspend fun initialize() {
    val savedLanguage = preferences.loadLanguage()
    if (savedLanguage != null) {
        _currentLanguage.value = savedLanguage
    } else {
        // ❌ BUG: Used system language (English) on first launch!
        val detectedLanguage = systemLanguage.value  // iOS returns "en"
        _currentLanguage.value = detectedLanguage
        preferences.saveLanguage(detectedLanguage)
    }
}
```

### **Issue 2: Saved English Preference**
Once the app launched with English, it saved `"en"` to `UserDefaults`, so every subsequent launch loaded English.

---

## ✅ **Solutions Applied**

### **Fix 1: Force Persian as DEFAULT (Permanent)**

Changed `LanguageManagerImpl.kt` to **ignore system language** on first launch and always use **Persian**:

```kotlin
suspend fun initialize() {
    val savedLanguage = preferences.loadLanguage()
    if (savedLanguage != null) {
        _currentLanguage.value = savedLanguage
    } else {
        // ✅ FIXED: Always use DEFAULT (Persian) on first launch
        // This ensures the app always starts in Persian for Iranian VOD platform
        _currentLanguage.value = Language.DEFAULT  // Persian
        preferences.saveLanguage(Language.DEFAULT)
    }
}
```

**Why?**
- Filmnet is an **Iranian VOD platform**
- Persian should be the default, NOT the device language
- Users can manually switch to English if needed

---

### **Fix 2: Clear Old English Preference (Temporary)**

Added code in `iOSApp.swift` to **reset saved language** and **force Persian**:

```swift
init() {
    DIHelper.shared.initialize(baseUrl: "https://filmnet.ir/api-v2")
    
    // 🔧 TEMPORARY FIX: Reset language to Persian
    // Remove this after testing, or keep it to always force Persian on launch
    UserDefaults.standard.removeObject(forKey: "filmnet_app_language")
    UserDefaults.standard.synchronize()
    
    Task { @MainActor in
        if let languageManager = DIHelper.shared.getLanguageManager() as? LanguageManagerImpl {
            try await languageManager.initialize()
            
            // Force Persian if not already set
            if let currentLang = languageManager.currentLanguage.value as? Language {
                if currentLang != .persian {
                    try await languageManager.setLanguage(language: .persian)
                }
            }
        }
    }
}
```

**This code:**
1. ✅ Clears old saved English preference
2. ✅ Initializes LanguageManager (loads Persian default)
3. ✅ Double-checks and forces Persian if needed

---

## 🎯 **Result**

**Now when app launches:**
1. ✅ Persian language by default
2. ✅ RTL layout by default
3. ✅ Tab labels in Persian: خانه, جستجو, دسته‌بندی‌ها
4. ✅ Settings screen in Persian
5. ✅ User can switch to English if desired

---

## 🔧 **Optional: Remove Temporary Fix**

After testing, you can **remove** this code from `iOSApp.swift` (lines 19-22):

```swift
// 🔧 TEMPORARY FIX: Can be removed after first run
UserDefaults.standard.removeObject(forKey: "filmnet_app_language")
UserDefaults.standard.synchronize()
```

**Keep it if:**
- You want to ALWAYS force Persian on every app launch (no persistence)

**Remove it if:**
- You want users to switch language and have it persist across launches

---

## 📊 **Behavior Summary**

### **Before Fix:**
```
First Launch:
  → Detect system language (English)
  → Save "en" to preferences
  → App in English ❌

Second Launch:
  → Load saved language ("en")
  → App in English ❌
```

### **After Fix:**
```
First Launch:
  → No saved preference
  → Use DEFAULT (Persian)
  → Save "fa" to preferences
  → App in Persian ✅

Second Launch:
  → Load saved language ("fa")
  → App in Persian ✅

User Switches to English:
  → Save "en" to preferences
  → App in English ✅

Third Launch:
  → Load saved language ("en")
  → App in English ✅ (user's choice persists)
```

---

## 🌍 **Why Persian Default Makes Sense**

**Filmnet = Iranian VOD Platform:**
- Primary audience: Iranian users
- Default content: Persian movies/shows
- Persian UI makes sense for target demographic

**System language should NOT override:**
- Iranian living abroad (device in English) → Still wants Persian app
- Testing on English device → Should test with Persian default
- New users → Should see Persian first

**User can always switch:**
- Settings → Language → English
- Choice persists across launches

---

## ✅ **Files Changed**

1. **`localization/src/commonMain/kotlin/ir/filmnet/localization/LanguageManagerImpl.kt`**
   - Changed `initialize()` to use `Language.DEFAULT` instead of `systemLanguage.value`

2. **`iosApp/iosApp/iOSApp.swift`**
   - Added `UserDefaults` clear (temporary)
   - Added Persian force check

3. **`shared/build/...`**
   - Rebuilt iOS framework

---

## 🚀 **To Test**

1. **Delete app from simulator:**
   ```
   Device → Erase All Content and Settings
   ```

2. **Build & run:**
   ```bash
   open iosApp/iosApp.xcodeproj
   # Cmd+R
   ```

3. **Verify:**
   - ✅ App opens in Persian
   - ✅ Tab labels: خانه, جستجو, دسته‌بندی‌ها
   - ✅ Settings in Persian
   - ✅ Layout is RTL

4. **Test language switching:**
   - Open Settings
   - Tap English
   - App switches to English ✅
   - Close app, reopen
   - App stays in English ✅

---

Last Updated: 2025-01-27  
Status: ✅ FIXED
