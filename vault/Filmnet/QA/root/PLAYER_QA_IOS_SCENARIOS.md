---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "PLAYER QA IOS SCENARIOS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PLAYER_QA_IOS_SCENARIOS.md
source_sha: a7598aeec7d03196421db8af48e693c53649bdbdff0ba6a1f367d48b777aa927
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet iOS Player — QA Test Scenarios

**For:** QA engineers, release managers, TestFlight builds  
**App surface:** `VideoPlayer.swift` (AVPlayer / AVKit)  
**Last updated:** 2026-06-07  
**Companion doc:** [PLAYER_QA_ANDROID_SCENARIOS.md](PLAYER_QA_ANDROID_SCENARIOS.md) (Android PDF)

This guide mirrors the Android player QA doc but focuses on **iOS-specific behavior**: PiP, Live Activities, remote controls, safe areas, and AVPlayer quirks. Each scenario is human-readable and maps to XCUITest where automation exists.

---

## How to use this document

1. Run on a **physical iPhone** (PiP, rotation, Dynamic Island, background audio need real hardware).
2. Complete **P0** in **English** and **Persian (RTL)** before release.
3. Run the **XCUITest player battery** on a device with `FILMNET_RUN_IOS_PLAYER_TESTS=1`.
4. Use **monkey & stress** sections for launch-week confidence.

**Build:** Debug or TestFlight on iOS 16+ (Live Activities / Dynamic Island on supported devices).

---

## Before you start

| What you need | Why |
|---------------|-----|
| Logged-in account with subscription | Entitled VOD |
| Staging content UUID | Repeatable manual + UI tests |
| HLS with skip intro / next episode | Titration chips |
| Live channel | Live section |
| Downloaded title | Offline |
| Device with PiP support | AND-14 equivalent |
| Dynamic Island device (optional) | Live Activity QA |

**Run automated tests:**

```bash
FILMNET_RUN_IOS_PLAYER_TESTS=1 xcodebuild test \
  -project apps/iosApp/iosApp.xcodeproj \
  -scheme iosApp \
  -destination 'platform=iOS,id=<DEVICE_UDID>'
```

Optional: `FILMNET_UI_TEST_PLAYER_MONKEY_ITERATIONS=120`, `FILMNET_UI_TEST_PLAYER_RAPID_OPEN_CLOSE=20`.

---

## Part 1 — Core playback (P0)

### IOS-01 — Watch opens player and playback starts

**Steps:** Detail → **Watch** → wait up to 15s.

**You should see:** Fullscreen player, audio, progress moving, back affordance, transport overlay.

**Watch out for:** Black screen, silent hang, immediate dismiss.

**Automation:** `FilmnetPlayerCompletenessUITests.testPlay01_playerOpensFromWatchButton`, `testPlay03_controlsVisibleOnLaunch`

---

### IOS-02 — Pause and resume

**Steps:** Tap pause → play.

**You should see:** State matches icon; rapid taps do not crash.

**Automation:** `FilmnetPlayerCompletenessUITests.testPlay02_pauseResumeTapDoesNotCrash`

---

### IOS-03 — ±10 second seek

**Steps:** Show controls → **−10s** / **+10s**; double-tap left/right on video.

**You should see:** ~10s jumps; clamps at start/end; progress updates.

**Automation:** `FilmnetPlayerExtendedUITests.play03_seekButtonsDoNotDismissPlayer`, seek sequence tests

---

### IOS-04 — Back returns to detail

**Steps:** Tap back.

**You should see:** Detail screen; tab bar intact; playback stopped; portrait if you forced landscape in player.

**Automation:** `FilmnetPlayerCompletenessUITests.testPlay04_backReturnsToDetail`, Extended `play04_backFromPlayerDoesNotLoseMainShell`

---

### IOS-05 — Guest cannot enter player

**Steps:** Log out → same title → Watch.

**You should see:** Auth / paywall — not player chrome.

**Automation:** `FilmnetPlayerGuestUITests`, `FilmnetPlayerExtendedUITests.play08_guestWatchNeverShowsPlayer`

---

## Part 2 — Titration & lock (P0 / P1)

### IOS-06 — Skip intro with hidden transport

**Steps:** Start during intro; do **not** tap to show controls; tap **Skip intro**.

**You should see:** Chip visible while transport auto-hidden; seek past intro works.

---

### IOS-07 — Skip next episode + dismiss

**Steps:** End credits → **Next episode** chip; test navigate and dismiss (X).

**You should see:** Autoplay on next; dismiss persists for session.

---

### IOS-08 — Lock controls

**Steps:** Lock → try scrub/seek → unlock via top hint; titration while locked.

**You should see:** Accidental gestures blocked; chips still work; unlock restores UI.

**Automation:** `FilmnetPlayerCompletenessUITests.testPlay06_lockUnlockControls`

---

## Part 3 — Gestures & sheets (P1)

### IOS-09 — Volume (left) and brightness (right)

**Steps:** Vertical swipe left half → volume HUD; right half → brightness overlay.

**You should see:** Legacy parity with Android; blocked during ads / lock.

---

### IOS-10 — Quality sheet (online only)

**Steps:** Open quality → change tier → dismiss.

**You should see:** Continuous playback; sheet dismisses; player stays up.

**Watch out for:** Offline → quality hidden.

**Automation:** `FilmnetPlayerCompletenessUITests.testPlay07_qualitySheetOpensAndDismisses`

---

### IOS-11 — Subtitles, audio, speed, font size

**Steps:** Cycle audio (if multiple), subtitles (including Off), font size, speed 1.5× → 1×.

**You should see:**
- Subtitle button absent when no text tracks.
- SDH tags: `te` / `tt` → localized deaf labels; audio `mai` → **پیش فرض**.
- Font size only when subtitles on.

**Automation:** `testPlay08_subtitleSheetOpensAndDismisses`, `testPlay09_speedSheetOpensAndDismisses`

---

### IOS-12 — Previous / next episode capsule

**Steps:** Open capsule → prev/next.

**You should see:** Sibling episode loads with autoplay.

---

## Part 4 — Ads, PiP, orientation (P1 / P2)

### IOS-13 — VAST pre-roll & fail-open

**Steps:** Valid VAST → skip → content. Then test bad URL / timeout / empty VAST.

**You should see:** Main content always reachable; no crash.

**Automation:** Manual (PLAY-10)

---

### IOS-14 — Picture-in-Picture

**Steps:** Play → swipe home or PiP button → return → close PiP.

**You should see:** Video in PiP; restore fullscreen; close stops playback.

**Watch out for:** PiP during ad; auto-PiP vs Live Activity gating on supported devices.

**Automation:** Manual

---

### IOS-15 — Orientation while player open

**Steps:** Rotate in player; exit.

**You should see:** Player respects landscape lock; app returns to portrait on exit.

**Automation:** Manual (PLAY-12)

---

## Part 5 — Background, lock screen & Live Activity (iOS-specific)

### IOS-16 — Background audio continues

**Steps:** Play → Home (no PiP) or lock device.

**You should see:** Audio continues per product rules; pause from Control Center works.

---

### IOS-17 — Lock screen / Control Center controls

**Steps:** While playing, use play/pause and ±10s from lock screen or Control Center.

**You should see:** Player state syncs; no desync crash on return.

---

### IOS-18 — Live Activity / Dynamic Island (if enabled)

**Steps:** Start playback on supported device.

**You should see:** Compact/expanded activity with title, progress; remote commands work; PiP behavior respects feature flag.

**Watch out for:** Activity ends on player dismiss; no duplicate Now Playing entries.

---

### IOS-19 — AirPods / route change

**Steps:** Connect/disconnect Bluetooth headphones mid-play.

**You should see:** Route switches; playback continues or pauses gracefully.

---

## Part 6 — Live streaming

### IOS-20 — Live channel entry

**Steps:** Live tile → Watch.

**You should see:** Player opens; live edge behavior; badge on detail if applicable.

---

### IOS-21 — Live transport

**Steps:** Pause, seek forward, hide controls.

**You should see:** Forward seek clamped; no crash.

---

### IOS-22 — Live network blip

**Steps:** Airplane ~5s during live.

**You should see:** Buffer or recoverable error.

---

## Part 7 — Offline downloads

### IOS-23 — Play download offline

**Steps:** Airplane mode → Downloads → completed item.

**You should see:** Local playback.

---

### IOS-24 — Offline transport parity

**Steps:** Pause, seek, lock, skip chips offline.

**You should see:** Same as online except no quality picker.

---

### IOS-25 — Missing / corrupt file

**Steps:** Remove file from sandbox (dev) or simulate corrupt → tap play.

**You should see:** Error UI; no crash.

---

## Part 8 — Edge cases & “what if” matrix

| Situation | What to do | Pass criteria |
|-----------|------------|---------------|
| Logout while playing | Log out from profile | Player dismisses; no ghost audio |
| Incoming call | Play → accept call | Pauses; resumes after |
| Low memory warning | Background heavy apps | Return → no black screen |
| Airplane mid-VOD | Toggle during play | Buffer or recover |
| Single audio/subtitle track | Open sheets | Hidden or single row |
| RTL Persian | Repeat IOS-01, 10, 11 | RTL layout; readable sheets |
| Video ends (repeat off) | Let finish | Replay overlay |
| Speed during ad | Change speed in pre-roll | Applies to main only |
| Safe area notch/Dynamic Island | Fullscreen controls | Nothing clipped |
| Split View / Stage Manager (iPad) | Open player | Usable layout (if supported) |

---

## Part 9 — Stress & monkey (bullet-proofing)

### IOS-STRESS-01 — Rapid open / close (automated)

**What happens:** Watch → player → back ×20.

**Pass:** No crash; main shell with tab bar.

**Automation:** `FilmnetPlayerStressUITests.rapidPlayerOpenCloseLoop`

---

### IOS-MONKEY-01 — Tagged chrome monkey (automated)

**What happens:** Random taps on accessibility-identified controls ×120.

**Pass:** No crash; returns to shell.

**Automation:** `FilmnetPlayerMonkeyUITests.monkeyTaggedActionsDoNotCrash`

---

### IOS-MONKEY-02 — Full player stress (manual — MONKEY-04)

**Steps:** Scrub/seek ×20, rotate ×10, PiP ×5, exit.

**Pass:** No hang; orientation reset; detail visible.

---

### IOS-MONKEY-03 — Orientation flood

**Steps:** Portrait ↔ landscape ×30 in player.

**Pass:** No crash; exit restores portrait.

---

### IOS-MONKEY-04 — Network chaos

**Steps:** Play 2 min; airplane 5s ×10 cycles.

**Pass:** Recovery or clear error each time.

---

### IOS-MONKEY-05 — Sheet spam

**Steps:** Rapid open/close quality, subtitle, speed, audio ×30 each.

**Pass:** No stuck sheets; player responsive.

---

### IOS-MONKEY-06 — Background / foreground flood

**Steps:** Home → return ×20 while playing.

**Pass:** Synced state; no duplicate audio.

---

## Part 10 — Accessibility

### IOS-A11Y-01 — VoiceOver on transport

**Steps:** Enable VoiceOver → traverse player controls.

**You should see:** Localized labels (FA/EN), logical focus order.

---

## Part 11 — Automation map

| Scenario ID | Test class | Method |
|-------------|------------|--------|
| IOS-01 | FilmnetPlayerCompletenessUITests | testPlay01_*, testPlay03_controlsVisibleOnLaunch |
| IOS-02 | FilmnetPlayerCompletenessUITests | testPlay02_* |
| IOS-03 | FilmnetPlayerExtendedUITests | play03_*, seek sequences |
| IOS-04 | FilmnetPlayerCompletenessUITests | testPlay04_* |
| IOS-05 | FilmnetPlayerGuestUITests / Extended | play08_guest* |
| IOS-08 | FilmnetPlayerCompletenessUITests | testPlay06_lockUnlockControls |
| IOS-10 | FilmnetPlayerCompletenessUITests | testPlay07_quality* |
| IOS-11 | FilmnetPlayerCompletenessUITests | testPlay08_subtitle*, testPlay09_speed* |
| IOS-STRESS-01 | FilmnetPlayerStressUITests | rapidPlayerOpenCloseLoop |
| IOS-MONKEY-01 | FilmnetPlayerMonkeyUITests | monkeyTaggedActionsDoNotCrash |

See [PLAYER_TESTS.md](PLAYER_TESTS.md) for tags and env vars.

---

## Sign-off sheet (iOS)

| ID | EN | FA (RTL) | Device | iOS | Build | Tester | Date | Result |
|----|:--:|:--------:|--------|-----|-------|--------|------|--------|
| IOS-01 | | | | | | | | |
| IOS-03 | | | | | | | | |
| IOS-06 | | | | | | | | |
| IOS-07 | | | | | | | | |
| IOS-08 | | | | | | | | |
| IOS-09 | | | | | | | | |
| IOS-10 | | | | | | | | |
| IOS-11 | | | | | | | | |
| IOS-14 | | | | | | | | |
| IOS-16 | | | | | | | | |
| IOS-18 | | | | | | | | |
| IOS-20 | | | | | | | | |
| IOS-23 | | | | | | | | |
| IOS-STRESS-01 | | | | | | | | |
| IOS-MONKEY-02 | | | | | | | | |

*Result:* Pass / Fail / Blocked / N/A + note.

---

## Related docs

- [PLAYER_TESTS.md](PLAYER_TESTS.md)
- [PLAYER_QA_MANUAL_SCENARIOS.md](PLAYER_QA_MANUAL_SCENARIOS.md)
- [IOS_DEVELOPMENT.md](../development/IOS_DEVELOPMENT.md)
- [STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md)
