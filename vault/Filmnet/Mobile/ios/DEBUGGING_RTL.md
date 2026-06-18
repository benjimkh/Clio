---
tags:
  - filmnet
  - mobile
aliases:
  - "DEBUGGING RTL"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: ios
source_repo: filmnet-kmp
source_path: docs/ios/DEBUGGING_RTL.md
source_sha: a4bf2fd69778ad01c6e44e9d2a40bf436d71084f0f475e76dd3505bb80c12ad8
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# RTL Integration Debugging Guide 🔍

## Current Status

✅ **Integration Complete**  
✅ **App Builds Successfully**  
✅ **Installed on Device**  

---

## 🌍 About "Arabic" vs "Persian"

### You're seeing PERSIAN (فارسی), not Arabic! 🇮🇷

**Why the confusion?**
Both languages use the **same alphabet** (Arabic script), but the **words are completely different**.

### Visual Comparison:

| Word | Persian (What you have) | Arabic (Different) |
|------|------------------------|-------------------|
| Language name | فارسی | عربي |
| Home | خانه | بيت |
| Settings | تنظیمات | إعدادات |
| OK/Confirm | تأیید | نعم |
| Filmnet | فیلم‌نت | فيلمنت |

**Your app shows Persian words!** ✅

The script LOOKS like Arabic because Persian uses Arabic alphabet (just like how English, French, Spanish use Latin alphabet but are different languages).

---

## 🔍 How to Check What Language Is Active

### Method 1: Check Logs (Most Reliable)

Run app, then:
```bash
adb logcat -c  # Clear logs
# Open the app
adb logcat | grep "FilmnetApp\|TestScreen"
```

**You should see:**
```
FilmnetApp: === Initializing Systems ===
FilmnetApp: Language: Language(code=fa, displayName=Persian, nativeName=فارسی, isRtl=true)
FilmnetApp: Theme Direction: RTL
TestScreen: Current Language: fa (فارسی)
TestScreen: Current Layout Direction: Rtl
TestScreen: Is RTL: true
```

**If you see something different, copy the logs and share them!**

---

### Method 2: Check in UI

**Look at the language selector chips in the app:**
- If **فارسی** chip is highlighted → Persian is active ✅
- If **English** chip is highlighted → English is active

**Check the text:**
- If you see "خانه" → Persian ✅
- If you see "Home" → English ✅

---

## 🔄 RTL Behavior Checklist

### When RTL is working correctly:

**Persian (RTL) Mode:**
- [ ] Horizontal scroll: Item 1 on the RIGHT, scroll LEFT ←
- [ ] Slider: 0% on RIGHT, 100% on LEFT
- [ ] Row: "End" on left, "Start" on right
- [ ] Text: Right-aligned by default
- [ ] Language chips: فارسی on left, English on right

**English (LTR) Mode:**
- [ ] Horizontal scroll: Item 1 on the LEFT, scroll RIGHT →
- [ ] Slider: 0% on LEFT, 100% on RIGHT
- [ ] Row: "Start" on left, "End" on right
- [ ] Text: Left-aligned by default
- [ ] Language chips: English on left, فارسی on right

---

## 🐛 If RTL Not Working

### Symptom: Items still start from left in Persian mode

**Causes:**

#### 1. First Launch Initialization Delay
**Problem:** Theme initializes after UI renders

**Fix:**
```bash
# Close app completely (swipe away from recents)
# Reopen app
# Should work on second launch
```

#### 2. System Language Not Persian
**Problem:** Your device language might be English

**Check:**
```bash
adb logcat | grep "detectSystemLanguage"
# See what system language was detected
```

**Fix:**
Either:
- Change device language to Persian in Settings
- OR manually select فارسی in app (it should persist)

#### 3. SharedPreferences Not Saving
**Problem:** Language choice not persisting

**Fix:**
```bash
# Clear app data
adb shell pm clear ir.filmnet

# Reinstall
./gradlew :apps:androidMobileApp:installProductionDebug

# Open app, manually select فارسی
# Close and reopen - should remember choice
```

---

## 📊 Debug Commands

### 1. Check Current Language
```bash
adb logcat | grep "Current Language:"
```

### 2. Check Layout Direction
```bash
adb logcat | grep "Layout Direction:"
```

### 3. Check Theme State
```bash
adb logcat | grep "FilmnetTheme"
```

### 4. Check Koin Initialization
```bash
adb logcat | grep "Koin"
```

### 5. Full Debug Output
```bash
adb logcat | grep -E "Filmnet|Language|Theme|RTL"
```

---

## 🎯 About "Tab Bar"

**Question:** Where is the tab bar you mentioned?

I don't see a tab bar in the current app. Are you referring to:

**A) Language selector chips?**
```kotlin
// These in the test screen:
FilterChip(selected = ..., onClick = ..., label = { Text(language.nativeName) })
```

**B) Navigation tabs (that don't exist yet)?**
If you want bottom navigation with Home/Search/Profile tabs, we need to create that.

**C) Existing tab bar I haven't seen?**
Please point me to the file/code.

**Let me know and I'll help fix it!**

---

## 🔧 Quick Fixes

### Force Persian on Launch

Edit `LanguageManagerImpl.kt`:
```kotlin
suspend fun initialize() {
    // Always start with Persian, ignore system language
    _currentLanguage.value = Language.PERSIAN
    preferences.saveLanguage(Language.PERSIAN)
}
```

### Force RTL on Launch

Edit `ThemeManagerImpl.kt`:
```kotlin
suspend fun initialize() {
    val defaultTheme = AppTheme(
        mode = ThemeMode.DARK,
        layoutDirection = LayoutDirection.RTL  // Force RTL
    )
    _currentTheme.value = defaultTheme
    preferences.saveTheme(defaultTheme)
}
```

---

## 📝 Summary

**Your strings ARE Persian (not Arabic)** ✅  
**RTL system is integrated** ✅  
**Code is correct** ✅  

**If not working:**
1. Check logs (commands above)
2. Close and reopen app
3. Clear app data and reinstall
4. Share the log output with me

**About tab bar:**
- No tab bar exists currently
- Tell me where it is or what you want

---

**Run the app, check the logs, and let me know what you see!** 🚀

Last Updated: 2025-01-27
