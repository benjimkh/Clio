---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "PLAYER QA MANUAL SCENARIOS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PLAYER_QA_MANUAL_SCENARIOS.md
source_sha: e2605002cb638a06eaeb3fe513aa40dc10be3a613aab3e0a89b1fea7bc11ae19
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet KMP — Player Manual QA Test Scenarios

**Audience:** QA, release managers  
**Platforms:** Android (`FilmnetPlayerScreen.kt`) + iOS (`VideoPlayer.swift`)  
**Last updated:** 2026-06-06  
**Related:** [PLAYER_TESTS.md](PLAYER_TESTS.md) · [QA_UI_TEST_SCENARIOS.md](QA_UI_TEST_SCENARIOS.md) · [UI_TEST_BATTERY.md](UI_TEST_BATTERY.md)

**Platform PDFs (human-readable QA + automation map):**
- Android: [PLAYER_QA_ANDROID_SCENARIOS.md](PLAYER_QA_ANDROID_SCENARIOS.md) · [PDF](PLAYER_QA_ANDROID_SCENARIOS.pdf)
- iOS: [PLAYER_QA_IOS_SCENARIOS.md](PLAYER_QA_IOS_SCENARIOS.md) · [PDF](PLAYER_QA_IOS_SCENARIOS.pdf)

Regenerate PDFs: `python3 scripts/generate-player-qa-pdf.py` (requires `fpdf2`; use Python 3.11 if system Python fails).

Run each scenario on **both Android and iOS** unless marked platform-specific. Test in **EN** and **FA (RTL)** for transport chrome and titration chips.

---

## Prerequisites

| Item | Notes |
|------|--------|
| **Build** | Android `stagingDebug`; iOS Debug or TestFlight. After KMP changes: `./apps/iosApp/build-framework.sh` |
| **Account** | Logged-in user with active subscription / entitlement |
| **Online VOD** | Movie or episode with HLS stream; prefer content with skip-intro + end-credits titration |
| **Online live** | Active live channel from home or category widget |
| **Offline** | Completed download in Downloads; play from offline list |
| **VAST (optional)** | Staging title with pre-roll configured |
| **Series (optional)** | Serial with next-episode metadata for skip-next chip |
| **Device** | Physical device recommended for PiP, orientation, volume/brightness gestures, phone-call interrupt |

**Sign-off columns:** Pass / Fail / Blocked / N/A — record build number, device, OS, language.

---

## Section A — Online VOD playback

### VOD-PLAY-01 — Launch and start playback

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Preconditions** | Entitled movie or episode; network on |
| **Steps** | 1. Open video detail → tap Watch. 2. Wait for player fullscreen. |
| **Expected** | Video plays with audio within ~15s. Transport chrome visible (back, title, progress, controls). No black screen hang. |
| **Edge** | Resume dialog if watch progress > 5s (iOS detail). Choosing resume vs restart seeks correctly. |

### VOD-PLAY-02 — Pause, resume, replay

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | 1. Tap pause → video stops, icon shows play. 2. Tap play → resumes. 3. Seek to end (or let finish without repeat) → replay overlay appears. 4. Tap replay → plays from start. |
| **Expected** | State matches icon. Replay only when ended and repeat off. Center buffering spinner visible while rebuffering (not blank center). |

### VOD-PLAY-03 — Seek ±10 seconds

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | 1. Show controls. 2. Tap −10s and +10s buttons. 3. Double-tap left/right half of video (controls may be hidden). |
| **Expected** | Position moves ~10s per action. Double-tap uses **current** position (not stale). Progress bar updates. |
| **Edge** | Seek near 0 or duration clamps correctly. |

### VOD-PLAY-04 — Controller auto-hide and reveal

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Tap once to show controls. 2. Wait ~4s without interaction. 3. Tap video to reveal again. |
| **Expected** | Transport scrim fades out. **Skip intro** and **skip next episode** chips **stay visible** during hide (do not require tap to skip). Watermark/title chrome may hide per design. |

### VOD-PLAY-05 — Skip intro (start titration)

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Preconditions** | Content with start titration window |
| **Steps** | 1. Start playback during intro. 2. Without tapping to show controls, confirm skip-intro chip visible. 3. Tap skip intro. |
| **Expected** | Seeks past intro end. Chip disappears. Works while controls auto-hidden and while controls **locked**. |

### VOD-PLAY-06 — Skip next episode (end titration)

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Preconditions** | Series episode with next episode id |
| **Steps** | 1. Seek into end-credits window (or play through). 2. Confirm skip-next chip visible with dismiss. 3. Tap next → navigates to next episode. 4. On another run, dismiss chip → stays dismissed for session. |
| **Expected** | Chip visible during control auto-hide. Dismiss (X) hides chip without navigating. |

### VOD-PLAY-07 — Lock controls

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Lock from bottom row. 2. Tap screen → unlock hint (top-end). 3. Try seek/scrub/double-tap. 4. Confirm skip intro / skip next still tappable. |
| **Expected** | Transport hidden; accidental seeks blocked. Titration chips remain available. Unlock restores controls. |

### VOD-PLAY-08 — Volume and brightness gestures

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Vertical swipe on **left** half → volume overlay + system volume changes. 2. Vertical swipe on **right** half → brightness overlay + screen brightness changes. |
| **Expected** | Matches **legacy Android** (volume left, brightness right). Overlays fade ~1.5s after release. Blocked when locked or ad playing. |

### VOD-PLAY-09 — Quality selection (online only)

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Preconditions** | Multi-bitrate HLS |
| **Steps** | 1. Open quality sheet. 2. Select lower then higher tier while playing. 3. Confirm playback continues without full restart flash. 4. Subtitle/audio selection unchanged after quality change (iOS). |
| **Expected** | Quality switches via bitrate cap; no item-replace flash on iOS. Sheet dismisses; label updates. |

### VOD-PLAY-10 — Audio, subtitle, font size, speed

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Open audio sheet (if >1 track) → switch track. 2. Open subtitle sheet → select FA track, then Off. 3. If subtitles active, open font size → change preset. 4. Open speed → 1.5× then 1×. |
| **Expected** | Separate audio and subtitle buttons. Subtitle button **hidden** when no subtitle tracks (iOS). Font size only when subtitles exist. Speed applies to content (not ads). |

### VOD-PLAY-11 — Previous / next episode bar

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Preconditions** | Series with prev/next metadata |
| **Steps** | 1. Open prev/next capsule in player. 2. Tap previous / next. |
| **Expected** | Navigates to sibling episode with autoplay. Capsule auto-hides on its own timer; titration chips unaffected. |

### VOD-PLAY-12 — Exit player

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | Tap back / close. |
| **Expected** | Returns to video detail; orientation restored; playback stopped. |

### VOD-PLAY-13 — VAST pre-roll (staging)

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Preconditions** | Content with valid VAST URL |
| **Steps** | 1. Start watch. 2. Pre-roll plays before content. 3. Skip when allowed. |
| **Expected** | Content starts after ad completes or skip. **Malformed VAST URL** → content plays (fail-open, no black screen). Empty/timeout VAST → content plays. |

### VOD-PLAY-14 — Picture-in-picture

| Field | Detail |
|-------|--------|
| **Priority** | P2 |
| **Steps** | 1. Start playback. 2. Background app or PiP button. 3. Return to full player. |
| **Expected** | PiP when supported; auto-PiP on background if enabled. Titration/VAST rules per platform docs. |

### VOD-PLAY-15 — Audio interruption (iOS)

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Play content. 2. Trigger incoming call or Siri (or simulate interruption). 3. End interruption. |
| **Expected** | Pauses during interrupt; resumes when system allows. UI play/pause state synced. |

### VOD-PLAY-16 — Accessibility (Android TalkBack)

| Field | Detail |
|-------|--------|
| **Priority** | P2 |
| **Steps** | Enable TalkBack; focus transport controls. |
| **Expected** | Localized FA/EN content descriptions (back, lock, play, seek, quality, etc.) — not hardcoded English only. |

---

## Section B — Online live playback

### LIVE-PLAY-01 — Join live stream

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Preconditions** | Active live program |
| **Steps** | 1. Tap live tile (home/category). 2. Tap Watch / Play live. |
| **Expected** | Player opens; live edge plays with acceptable latency. Live indicator if shown on detail. |

### LIVE-PLAY-02 — Live transport controls

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | Pause, attempt seek forward, show/hide controls. |
| **Expected** | Pause may be limited or resume to live edge per product rules. Seek forward clamped to live edge. Controls auto-hide/reveal works. |

### LIVE-PLAY-03 — Live quality and audio

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | Change quality and audio track if offered. |
| **Expected** | Switch without crash; returns to live playback. Quality hidden if single rung only. |

### LIVE-PLAY-04 — Live exit and background

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Back to prior screen. 2. Background during live → return. |
| **Expected** | Clean exit; no audio leak. Resume or reconnect per platform policy. |

### LIVE-PLAY-05 — Live error recovery

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | Toggle airplane mode briefly during live. |
| **Expected** | Buffering spinner or error with recovery; no permanent black screen. |

### LIVE-PLAY-06 — Live + lock / gestures

| Field | Detail |
|-------|--------|
| **Priority** | P2 |
| **Steps** | Lock controls; volume swipe left; brightness swipe right. |
| **Expected** | Same gesture sides as VOD. Lock blocks seek; volume still adjustable if product allows. |

---

## Section C — Offline (downloaded) playback

### OFF-PLAY-01 — Play from Downloads

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Preconditions** | Completed download; airplane mode optional |
| **Steps** | 1. Open Downloads. 2. Tap downloaded title. |
| **Expected** | Player opens; local file plays without network. |

### OFF-PLAY-02 — Offline transport parity

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | Pause/resume, ±10s seek, double-tap seek, auto-hide, lock. |
| **Expected** | Same behavior as online VOD except features below. |

### OFF-PLAY-03 — Quality hidden offline

| Field | Detail |
|-------|--------|
| **Priority** | P0 |
| **Steps** | Open bottom transport row. |
| **Expected** | **No quality button** (offline file is fixed resolution). Audio/subtitle/speed still available if present in file. |

### OFF-PLAY-04 — Offline subtitles and audio

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | Switch embedded audio/subtitle tracks; change font size. |
| **Expected** | Works from embedded tracks; subtitle button hidden if none. |

### OFF-PLAY-05 — Offline skip intro / skip next

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Preconditions** | Downloaded episode with titration metadata |
| **Steps** | Confirm skip chips during offline play. |
| **Expected** | Same titration UX as streaming; chips stay visible when controls hidden. |

### OFF-PLAY-06 — Offline exit and file integrity

| Field | Detail |
|-------|--------|
| **Priority** | P1 |
| **Steps** | 1. Play halfway → exit. 2. Re-open same download. |
| **Expected** | Resumes or starts cleanly; no corrupt playback. Progress may reset per product (document actual). |

### OFF-PLAY-07 — Offline error paths

| Field | Detail |
|-------|--------|
| **Priority** | P2 |
| **Steps** | Delete file from storage (or corrupt) while listed; attempt play. |
| **Expected** | Clear error; no crash. App offers re-download or remove row. |

---

## Section D — Cross-mode regression matrix

| Scenario | Online VOD | Online live | Offline |
|----------|:----------:|:-----------:|:-------:|
| Start / pause / resume | ✓ | ✓ | ✓ |
| ±10s seek + double-tap | ✓ | Limited | ✓ |
| Auto-hide + titration chips | ✓ | ✓ | ✓ |
| Lock + titration chips | ✓ | ✓ | ✓ |
| Volume L / brightness R | ✓ | ✓ | ✓ |
| Quality sheet | ✓ | ✓ | **Hidden** |
| VAST pre-roll | ✓ | N/A | N/A |
| PiP / background | ✓ | ✓ | ✓ |
| FA / RTL chrome | ✓ | ✓ | ✓ |
| TalkBack labels (Android) | ✓ | ✓ | ✓ |

---

## Section E — Automation reference (smoke subset)

Automated UI tests cover a subset (see [PLAYER_TESTS.md](PLAYER_TESTS.md)):

| ID | Manual scenario | Automated |
|----|-----------------|-----------|
| PLAY-01 | Start playback | Auto — Completeness |
| PLAY-02 | Pause / resume | Auto — Completeness |
| PLAY-03 | Seek ±10s | Auto — Extended |
| PLAY-04 | Exit → detail | Auto — Completeness |
| PLAY-07 | Quality sheet | Auto — Completeness (skips offline) |
| PLAY-08 | Subtitle sheet | Auto — Completeness |
| PLAY-09 | Speed sheet | Auto — Completeness |
| PLAY-10 | VAST | Manual only |
| PLAY-11 | PiP | Manual only |
| PLAY-12 | Orientation | Manual only |

```bash
FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
FILMNET_RUN_IOS_PLAYER_TESTS=1 FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
```

---

## Sign-off sheet (per release)

| Scenario ID | Android EN | Android FA | iOS EN | iOS FA | Tester | Date | Notes |
|-------------|:----------:|:----------:|:------:|:------:|--------|------|-------|
| VOD-PLAY-01 | | | | | | | |
| VOD-PLAY-05 | | | | | | | |
| VOD-PLAY-06 | | | | | | | |
| VOD-PLAY-08 | | | | | | | |
| VOD-PLAY-09 | | | | | | | |
| VOD-PLAY-13 | | | | | | | |
| LIVE-PLAY-01 | | | | | | | |
| OFF-PLAY-01 | | | | | | | |
| OFF-PLAY-03 | | | | | | | |

*Expand rows as needed for full RC coverage.*

---

## Jira traceability (Sprint 30 player fixes)

| Ticket | Validates |
|--------|-----------|
| FS-2269 | VOD-PLAY-13 malformed VAST fail-open |
| FS-2270 | VOD-PLAY-04, 05, 06 |
| FS-2271 | VOD-PLAY-09 quality without item replace |
| FS-2272 | VOD-PLAY-08 volume/brightness sides |
| FS-2273 | VOD-PLAY-05, 06, 07 lock + titration |
| FS-2274 | VOD-PLAY-10 subtitle button gating |
| FS-2275 | VOD-PLAY-03 double-tap seek accuracy |
| FS-2276 | VOD-PLAY-15 audio interruption |
| FS-2277 | VOD-PLAY-16 TalkBack labels |
| FS-2278–2280 | Polish (logging, dead code, buffering spinner) |
