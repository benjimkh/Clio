---
tags:
  - filmnet
  - mobile
  - player
categories:
  - teams
  - mobile
  - player
aliases:
  - "README"
created: 2026-06-14
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: player
source_repo: filmnet-kmp
source_path: docs/player/README.md
source_sha: 17fd274e47b0ddc86350d59832865984a29e8d9c45d900db96668642ca624c06
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Player Module Documentation 🎬

Complete documentation for the Filmnet video player module.

---

## 📚 Documentation Files

### 1. **PLAYER_MODULE_COMPLETE.md** (MUST READ)
> **Super comprehensive reference** covering every edge case and gray area.

**What's inside:**
- Complete module overview
- All components explained in detail
- Format support matrix
- Ad management (VAST & IMA)
- Local proxy architecture
- Platform-specific implementations
- 12+ edge cases with solutions
- Complete API reference
- Troubleshooting guide
- Comprehensive FAQ

**Read this for:** Understanding the entire module

---

### 2. **QUICK_START.md**
> **10-minute setup guide** when ready to integrate.

**What's inside:**
- Platform overview
- Minimal integration steps
- Basic usage examples
- Format support quick reference

**Read this for:** Quick integration when ready

---

### 3. **ARCHITECTURE.md**
> **Technical architecture** and design decisions.

**What's inside:**
- Why multi-player approach
- Why local proxy for Apple TV
- Why IMA SDK for ads
- Data flow diagrams
- Component interactions
- Performance considerations
- Security considerations
- Future enhancements

**Read this for:** Understanding design decisions

---

### 4. **DEPENDENCIES.md**
> **Complete dependency guide** for all platforms.

**What's inside:**
- Android dependencies (ExoPlayer, IMA)
- iOS dependencies (AVPlayer, VLC, IMA)
- Apple TV dependencies (AVPlayer, FFmpeg, IMA, GCDWebServer)
- Version compatibility matrix
- CocoaPods setup
- Troubleshooting dependency issues

**Read this for:** Setting up external dependencies

---

### 5. **INTEGRATION_WHEN_READY.md**
> **Step-by-step integration guide** when ready to add player to app.

**What's inside:**
- Pre-integration checklist
- Detailed integration steps
- Migration from existing player
- Common integration issues
- Performance optimization tips
- Analytics integration

**Read this for:** Actually integrating the module

---

### 6. **SMART_BUFFERING.md** ⭐ NEW
> **Smart buffering system** - Your custom buffering requirements.

**What's inside:**
- Conservative forward buffering (30-60 sec)
- Keep all played content (storage-aware)
- Instant seeks to buffered content
- Continuous forward buffering on backward seeks
- Wi-Fi vs mobile data strategies
- 10+ edge cases and scenarios
- Platform implementation details

**Read this for:** Understanding the smart buffering system

---

### 7. **STREAM_TRACK_LABELS.md** ⭐
> **Filmnet HLS track tags & accessibility flags** (`mai`, `te`, `tt`, deaf subtitles, silent film).

**What's inside:**
- Non-standard HLS language codes (SDH + default audio)
- Content `flag` tokens (`has_deaf_subtitle`, `silent_film`)
- `original_name` vs in-player labels
- Code map (KMP, Android, iOS) and localization keys
- Manual QA checklist

**Read this for:** Player subtitle/audio menus, content detail badges, legacy Indra parity

---

## 🎯 Current Status

**Module Status:** ✅ **BUILT but NOT INTEGRATED**

**What's Ready:**
- ✅ All infrastructure code
- ✅ Platform implementations (Android, iOS, tvOS)
- ✅ Ad management system
- ✅ Local proxy for Apple TV
- ✅ Comprehensive documentation
- ✅ Builds successfully
- ✅ Exported via shared module

**What's NOT Yet Done:**
- ⏳ External dependencies not added (ExoPlayer, VLC, FFmpeg)
- ⏳ Player wrapper implementations have TODOs
- ⏳ Not integrated into app modules
- ⏳ No player UI yet

---

## 🚀 When Ready to Integrate

**Follow this order:**

1. **Read PLAYER_MODULE_COMPLETE.md** (understand the module)
2. **Read DEPENDENCIES.md** (know what dependencies needed)
3. **Read ARCHITECTURE.md** (understand design)
4. **Follow INTEGRATION_WHEN_READY.md** (step-by-step integration)
5. **Use QUICK_START.md** (quick reference)

**Estimated Time:** 4-8 hours for full integration

---

## 📊 Quick Facts

**Supported Platforms:**
- ✅ Android Mobile
- ✅ Android TV
- ✅ iOS
- ✅ Apple TV (tvOS)

**Supported Formats:**
- ✅ MP4, MOV, M4V, HLS (all platforms, native)
- ✅ MKV, FLV, WebM (Android: native, iOS: VLC, tvOS: proxy)

**Ad Support:**
- ✅ Pre-roll, mid-roll, post-roll
- ✅ VAST/VMAP/VPAID (via IMA SDK)
- ✅ Skip buttons, click-through
- ✅ Tracking events

**Special Features:**
- ✅ Local proxy server (Apple TV for MKV)
- ✅ Container remuxing (MKV → MP4, no transcoding)
- ✅ Format auto-detection
- ✅ Smart player selection
- ✅ Reactive state management
- ✅ Filmnet HLS track label mapping (`mai` / `te` / `tt`) — see **STREAM_TRACK_LABELS.md**

---

## 🎬 Architecture Summary

```
Video URL
    ↓
PlayerFactory (platform-specific)
    ↓
┌───────────┬──────────────┬────────────────┐
│  Android  │     iOS      │   Apple TV     │
│           │              │                │
│ ExoPlayer │ AVPlayer/VLC │ AVPlayer+Proxy │
│    +      │      +       │      +         │
│ IMA SDK   │  IMA SDK     │   IMA SDK      │
└───────────┴──────────────┴────────────────┘
    ↓
Unified PlayerInterface API
    ↓
Your App
```

---

## ⚠️ Important Notes

1. **NOT a feature module** - This is infrastructure (like network, theme)
2. **NO UI included** - UI is built in app modules
3. **Requires external deps** - ExoPlayer, VLC, FFmpeg (not auto-installed)
4. **Platform-aware** - Different strategies per platform
5. **Ad-ready** - IMA SDK integration built-in

---

## 🆘 Need Help?

**For quick questions:**
- Check QUICK_START.md

**For technical details:**
- Read PLAYER_MODULE_COMPLETE.md

**For integration:**
- Follow INTEGRATION_WHEN_READY.md

**For dependencies:**
- Read DEPENDENCIES.md

**For architecture:**
- Read ARCHITECTURE.md

**For HLS track labels / SDH / silent film flags:**
- Read [STREAM_TRACK_LABELS.md](STREAM_TRACK_LABELS.md)

---

**Last Updated:** 2025-01-27  
**Version:** 1.0  
**Maintained By:** Filmnet Development Team
