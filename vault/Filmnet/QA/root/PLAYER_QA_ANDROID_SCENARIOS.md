---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "PLAYER QA ANDROID SCENARIOS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PLAYER_QA_ANDROID_SCENARIOS.md
source_sha: dc0c4922599ebf306e98005c958af8987d42dc5967a24af3cfac07cd7a20e9c8
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet Android Player — QA Test Scenarios

**For:** QA engineers, release managers, device lab  
**App surface:** `FilmnetPlayerScreen.kt` (Media3 / ExoPlayer)  
**Last updated:** 2026-06-07  
**Companion doc:** [PLAYER_QA_IOS_SCENARIOS.md](PLAYER_QA_IOS_SCENARIOS.md) (iOS PDF)

This guide is written so you can **run it by hand on a phone** or **map each scenario to an automated test**. Every scenario has an ID, plain-language steps, what “good” looks like, edge cases to poke at, and whether CI already covers it.

---

## How to use this document

1. **Before a release,** work through all **P0** scenarios in both **English** and **Persian (RTL)**.
2. Mark each row in the **sign-off sheet** at the end (Pass / Fail / Blocked / N/A).
3. Run the **automated battery** first — it catches regressions on the happy path and monkey taps.
4. Use **stress & monkey manual** sections when you want extra confidence before a big launch.

**Build:** `stagingDebug` or release candidate APK on a physical device (PiP, rotation, gestures need real hardware).

---

## Before you start

| What you need | Why |
|---------------|-----|
| Logged-in account with active subscription | Most VOD scenarios need entitlement |
| `FILMNET_UI_TEST_CONTENT_ID` staging UUID | Automation + repeatable manual title |
| Movie/episode with HLS + skip intro | Titration chips |
| Series episode with next episode | Skip-next chip |
| Live channel tile | Live section |
| Completed download | Offline section |
| Staging title with VAST pre-roll (optional) | Ad fail-open tests |
| TalkBack enabled (optional) | Accessibility section |

**Run automated tests:**

```bash
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
```

Optional tuning: `FILMNET_UI_TEST_PLAYER_MONKEY_ITERATIONS=120` (default), `FILMNET_UI_TEST_PLAYER_RAPID_OPEN_CLOSE=20`.

---

## Part 1 — Core playback (P0)

These must pass on every release candidate.

### AND-01 — Watch opens the player and video actually plays

**Why it matters:** If playback does not start, nothing else is worth testing.

**Steps:**
1. Open an entitled title → tap **Watch**.
2. Wait up to 15 seconds.

**You should see:** Fullscreen player, audio, moving progress bar, back button, transport overlay.

**Watch out for:** Black screen hang, instant crash, endless spinner.

**Automation:** `FilmnetPlayerCompletenessInstrumentedTest.play01_playerOpensFromWatchButton`, `play01_controlsVisibleOnLaunch`

---

### AND-02 — Pause and resume feel obvious

**Steps:**
1. Tap center **pause** → picture stops, icon shows play.
2. Tap **play** → resumes from same position.

**You should see:** Icon always matches state; no crash on rapid double-tap.

**Automation:** `play02_pauseResumeTapDoesNotCrash`

---

### AND-03 — ±10 second seek buttons work

**Steps:**
1. Show controls.
2. Tap **−10s** and **+10s** several times.
3. Double-tap left/right halves of the video (even when controls are hidden).

**You should see:** Position jumps ~10s; progress bar updates; at 0 or end, position clamps (no negative/weird duration).

**Watch out for:** Double-tap using stale position (known legacy bug — seek should use **current** time).

**Automation:** `FilmnetPlayerExtendedInstrumentedTest.play03_seekButtonsDoNotDismissPlayer`, `loggedInPlayerSeekAndPauseSequence`

---

### AND-04 — Back returns to detail (not a black hole)

**Steps:** Tap **back** on player.

**You should see:** Video detail screen; main tab bar still visible; playback stopped; portrait restored if you were in player landscape.

**Automation:** `play04_backReturnsToDetail`, `play04_backFromPlayerDoesNotLoseMainShell`

---

### AND-05 — Guest never sneaks into the player

**Steps:** Log out → open same title → tap Watch.

**You should see:** Auth overlay or purchase gate — **not** the player.

**Automation:** `FilmnetPlayerGuestInstrumentedTest`, `FilmnetPlayerExtendedInstrumentedTest.play08_guestWatchNeverShowsPlayer`

---

## Part 2 — Titration & lock (P0 / P1)

### AND-06 — Skip intro while controls are hidden

**Setup:** Content with start titration (skip intro metadata).

**Steps:**
1. Start during intro — **do not** tap to show controls.
2. Confirm **Skip intro** chip is visible.
3. Tap it.

**You should see:** Jumps past intro; chip disappears. Works even when main transport auto-hid.

**Watch out for:** Chip only appearing after tapping screen (regression).

---

### AND-07 — Skip next episode + dismiss

**Setup:** Series episode with next episode id.

**Steps:**
1. Seek into end credits (or play through).
2. Confirm **Next episode** chip with dismiss (X).
3. Tap next → navigates and autoplays.
4. On another run, tap X → chip stays dismissed for session.

**You should see:** Chips stay visible when transport auto-hides.

---

### AND-08 — Lock controls (but titration still works)

**Steps:**
1. Tap **lock** in bottom row.
2. Tap screen → unlock hint appears (top area).
3. Try scrubbing / double-tap seek → blocked.
4. While locked, tap **skip intro** or **skip next** if visible.

**You should see:** Transport hidden; accidental seeks blocked; titration chips still tappable; unlock restores controls.

**Automation:** `play02_lockUnlockControls` (Completeness)

---

## Part 3 — Gestures & sheets (P1)

### AND-09 — Volume left, brightness right (legacy parity)

**Steps:**
1. Vertical swipe on **left half** of video → volume overlay + system volume changes.
2. Vertical swipe on **right half** → brightness overlay changes.

**You should see:** Overlays fade ~1.5s after release. **Blocked** during ads or when locked.

---

### AND-10 — Quality picker (online only)

**Setup:** Multi-bitrate HLS on Wi‑Fi.

**Steps:**
1. Open **quality** sheet.
2. Pick lower tier, then higher.
3. Dismiss sheet.

**You should see:** Playback continues without full restart flash; sheet closes; player still visible.

**Watch out for:** Offline download → **quality button must be hidden**.

**Automation:** `play07_qualitySheetOpensAndDismisses` (skips if button hidden)

---

### AND-11 — Subtitles, audio, speed, font size

**Steps:**
1. **Audio** sheet (if >1 track) → switch track.
2. **Subtitle** sheet → pick Persian, then **Off** (بدون زیرنویس).
3. With subtitles on → **font size** preset.
4. **Speed** → 1.5× then back to 1×.

**You should see:**
- Subtitle button **hidden** when stream has no text tracks.
- Font size control only when subtitles are active.
- SDH legacy tags: `te` → انگلیسی (مخصوص ناشنوایان), `tt` → فارسی (مخصوص ناشنوایان).
- Audio `mai` tag → **پیش فرض**, not a raw language code.

**Automation:** `play08_subtitleSheetOpensAndDismisses`, `play09_speedSheetOpensAndDismisses`

---

### AND-12 — Previous / next episode capsule

**Setup:** Serial with prev/next metadata.

**Steps:** Open capsule → tap previous or next.

**You should see:** Navigates to sibling episode with autoplay; capsule hides on its own timer.

---

## Part 4 — Ads, PiP, orientation (P1 / P2)

### AND-13 — VAST pre-roll and fail-open

**Setup:** Staging title with valid VAST URL.

**Steps:**
1. Tap Watch → pre-roll plays.
2. Skip when allowed → main content starts.

**Edge cases (must not crash):**
- Malformed VAST URL → content plays anyway.
- Empty / timeout VAST → content plays.
- No `MediaFile` in VAST → skip to content.

**Automation:** Manual only (PLAY-10)

---

### AND-14 — Picture-in-picture

**Setup:** Android 8+, PiP allowed for app.

**Steps:**
1. Start playback → press **Home** or PiP button.
2. Return to full player; close PiP window.

**You should see:** Video continues in PiP; return restores fullscreen; closing PiP stops playback.

**Watch out for:** PiP during ad; PiP permission denied → graceful pause/background.

**Automation:** Manual (MONKEY-04 style)

---

### AND-15 — Landscape lock while player is open

**Steps:**
1. Open player (landscape lock engages).
2. Exit player.

**You should see:** App returns to portrait; no stuck sideways UI on home/detail.

**Watch out for:** Rotate during ad; tablet with different rules.

**Automation:** Manual (PLAY-12) — emulator rotation often flaky

---

## Part 5 — Live streaming

### AND-16 — Join a live channel

**Steps:** Home/category live tile → Watch live.

**You should see:** Player opens; live edge within acceptable delay; live badge on detail if applicable.

---

### AND-17 — Live transport rules

**Steps:** Pause, try seek forward, hide/show controls.

**You should see:** Seek forward clamped to live edge; pause/resume per product rules; no crash.

---

### AND-18 — Live + network blip

**Steps:** Toggle airplane mode ~5s during live.

**You should see:** Buffering or recoverable error — not permanent black screen.

---

## Part 6 — Offline downloads

### AND-19 — Play downloaded file

**Steps:** Airplane mode optional → Downloads → tap completed item.

**You should see:** Local playback without network.

**Automation:** `FilmnetDownloadsPlaybackInstrumentedTest` (shell open)

---

### AND-20 — Offline transport parity

**Steps:** Pause, ±10s, double-tap seek, lock, skip chips.

**You should see:** Same as online except **no quality button**.

---

### AND-21 — Broken / missing file

**Steps:** Delete file from storage (or corrupt) while row still listed → tap play.

**You should see:** Clear error, no crash; offer remove/re-download.

---

## Part 7 — Edge cases & “what if” matrix

| Situation | What to do | Pass criteria |
|-----------|------------|---------------|
| Logout while playing | Profile → log out | Player closes; no ghost audio |
| Incoming phone call | Play → receive call | Pauses; resumes cleanly after |
| Low memory trim | `adb shell am send-trim-memory … RUNNING_CRITICAL` then return | App survives; home reloads |
| Airplane during VOD | Toggle mid-play | Buffers or error + recovery |
| Only one audio track | Open audio sheet | Button hidden or single row |
| Only one quality | Open quality | Hidden or single option |
| RTL Persian UI | Repeat AND-01, 10, 11 | Labels RTL; sheets readable |
| Repeat on END | Let video finish (repeat off) | Replay overlay; tap restarts |
| Speed during ad | Change speed in pre-roll | Speed applies to main content only |
| Quality change | Switch quality with subtitles on | Subtitle track unchanged |

---

## Part 8 — Stress & monkey (bullet-proofing)

Automation runs these on every player UI battery. **Manual** versions add rotation/PiP/network that CI skips.

### AND-STRESS-01 — Rapid open / close (automated)

**What happens:** Watch → player → back ×20 (configurable), as fast as the UI allows.

**Pass:** No crash; ends on main shell with tab bar visible.

**Automation:** `FilmnetPlayerStressInstrumentedTest.rapidPlayerOpenCloseLoop`

---

### AND-MONKEY-01 — Tagged chrome monkey (automated)

**What happens:** Pseudo-random taps on tagged controls (`player_play_pause`, seek, lock, quality, subtitle, speed, …) ×120 iterations.

**Pass:** No crash; app returns to main shell.

**Automation:** `FilmnetPlayerMonkeyInstrumentedTest.monkeyTaggedActionsDoNotCrash`

---

### AND-MONKEY-02 — Full player stress (manual — MONKEY-04)

**Steps:**
1. Open player.
2. Random scrub / ±10s ×20.
3. Rotate device ×10.
4. PiP in/out ×5.
5. Exit to detail.

**Pass:** No ANR, no stuck black screen, orientation reset, detail visible.

---

### AND-MONKEY-03 — Orientation flood (manual)

**Steps:** Stay in player; rotate portrait ↔ landscape ×30 quickly.

**Pass:** No crash; lock respected; exit restores portrait.

---

### AND-MONKEY-04 — Network chaos during playback

**Steps:** Play 2 min → airplane 5s → off → repeat ×10.

**Pass:** Recovers or shows actionable error each time.

---

### AND-MONKEY-05 — Sheet spam

**Steps:** Rapidly open/close quality, subtitle, speed, audio sheets ×30 each.

**Pass:** No leaked overlays; player still responsive.

---

## Part 9 — Accessibility

### AND-A11Y-01 — TalkBack on transport

**Steps:** Enable TalkBack → focus player controls.

**You should see:** Localized FA/EN descriptions (back, play, seek, lock, quality…) — not hardcoded English-only strings.

---

## Part 10 — Automation map (quick reference)

| Scenario ID | Test class | Method |
|-------------|------------|--------|
| AND-01 | FilmnetPlayerCompletenessInstrumentedTest | play01_* |
| AND-02 | FilmnetPlayerCompletenessInstrumentedTest | play02_* |
| AND-03 | FilmnetPlayerExtendedInstrumentedTest | play03_*, loggedInPlayerSeekAndPauseSequence |
| AND-04 | FilmnetPlayerCompletenessInstrumentedTest | play04_* |
| AND-05 | FilmnetPlayerGuestInstrumentedTest / Extended | play08_guest* |
| AND-08 | FilmnetPlayerCompletenessInstrumentedTest | play02_lockUnlockControls |
| AND-10 | FilmnetPlayerCompletenessInstrumentedTest | play07_quality* |
| AND-11 | FilmnetPlayerCompletenessInstrumentedTest | play08_subtitle*, play09_speed* |
| AND-STRESS-01 | FilmnetPlayerStressInstrumentedTest | rapidPlayerOpenCloseLoop |
| AND-MONKEY-01 | FilmnetPlayerMonkeyInstrumentedTest | monkeyTaggedActionsDoNotCrash |

**UI test tags:** see [PLAYER_TESTS.md](PLAYER_TESTS.md) (`player_screen`, `player_play_pause`, …).

---

## Sign-off sheet (Android)

| ID | EN | FA (RTL) | Device | OS | Build | Tester | Date | Result |
|----|:--:|:--------:|--------|-----|-------|--------|------|--------|
| AND-01 | | | | | | | | |
| AND-03 | | | | | | | | |
| AND-06 | | | | | | | | |
| AND-07 | | | | | | | | |
| AND-08 | | | | | | | | |
| AND-09 | | | | | | | | |
| AND-10 | | | | | | | | |
| AND-11 | | | | | | | | |
| AND-13 | | | | | | | | |
| AND-14 | | | | | | | | |
| AND-16 | | | | | | | | |
| AND-19 | | | | | | | | |
| AND-STRESS-01 | | | | | | | | |
| AND-MONKEY-02 | | | | | | | | |

*Result:* Pass / Fail / Blocked / N/A + short note.

---

## Related docs

- [PLAYER_TESTS.md](PLAYER_TESTS.md) — CI battery
- [PLAYER_QA_MANUAL_SCENARIOS.md](PLAYER_QA_MANUAL_SCENARIOS.md) — cross-platform index
- [STREAM_TRACK_LABELS.md](../player/STREAM_TRACK_LABELS.md) — subtitle/audio SDH tags
- [QA_UI_TEST_SCENARIOS.md](QA_UI_TEST_SCENARIOS.md) — PLAY-01..13, MONKEY-04
