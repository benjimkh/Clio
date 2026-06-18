---
tags:
  - filmnet
  - qa
categories:
  - teams
  - qa
aliases:
  - "PLAYER TESTS"
created: 2026-06-14
cssclasses:
  - team-qa
  - clio-mirror
team: QA
topic: root
source_repo: filmnet-kmp
source_path: docs/testing/PLAYER_TESTS.md
source_sha: f1c673f580077751aaeda5c379ca3a1e0b0c9a4e97b91579ede49bdd90e1eb22
synced_at: 2026-06-14T12:19:59+00:00
upstream_status: active
clio_mirror: true
---

# Player UI tests

Full **player sector battery** — completeness, extended edge cases, guest gating, stress, and monkey suites.

## Suites

| Layer | Android | iOS | Focus |
|-------|---------|-----|--------|
| Guest | `FilmnetPlayerGuestInstrumentedTest` | `FilmnetPlayerGuestUITests` | Watch gated; player never opens for guest |
| Completeness | `FilmnetPlayerCompletenessInstrumentedTest` | `FilmnetPlayerCompletenessUITests` | PLAY-01..04, quality/speed sheets, lock/unlock |
| Extended | `FilmnetPlayerExtendedInstrumentedTest` | `FilmnetPlayerExtendedUITests` | Seek controls, back → detail, guest watch → auth |
| PiP / orientation | `FilmnetPlayerPipOrientationInstrumentedTest` | `FilmnetPlayerPipOrientationUITests` | PLAY-06/11/12 — device-lab matrix (see below) |
| VAST / resume | `FilmnetPlayerVastAndResumeInstrumentedTest` | `FilmnetPlayerResumeUITests` | PLAY-10 (`FILMNET_UI_TEST_VAST_CONTENT_ID`), VOD-02 (`FILMNET_UI_TEST_RESUME_CONTENT_ID`) |
| Stress | `FilmnetPlayerStressInstrumentedTest` | `FilmnetPlayerStressUITests` | Rapid watch → player → back loops |
| Monkey | `FilmnetPlayerMonkeyInstrumentedTest` | `FilmnetPlayerMonkeyUITests` | Pseudo-random tagged player chrome taps ×120 |

## Run full battery

```bash
FILMNET_UI_TEST_CONTENT_ID=<entitled-uuid> ./scripts/run-player-ui-tests.sh
FILMNET_RUN_IOS_PLAYER_TESTS=1 FILMNET_UI_TEST_CONTENT_ID=<uuid> ./scripts/run-player-ui-tests.sh
```

Tune intensity:

```bash
export FILMNET_UI_TEST_PLAYER_MONKEY_ITERATIONS=200
export FILMNET_UI_TEST_PLAYER_RAPID_OPEN_CLOSE=30
export FILMNET_UI_TEST_PLAYER_OPEN_TIMEOUT_MS=120000
./scripts/run-player-ui-tests.sh
```

## Office fixtures

Requires **logged-in** session + **`FILMNET_UI_TEST_CONTENT_ID`** pointing to staging content the office account can **watch** (entitled or free). See [AUTH_TEST_ACCOUNTS.md](AUTH_TEST_ACCOUNTS.md) and [VIDEO_DETAIL_TESTS.md](VIDEO_DETAIL_TESTS.md).

| Variable | Purpose |
|----------|---------|
| `FILMNET_UI_TEST_CONTENT_ID` | Entitled/playable content UUID (same as video detail) |
| `FILMNET_UI_TEST_PLAYER_OPEN_TIMEOUT_MS` | HLS load wait (default 90000) |

## Test tags

| Tag | Use |
|-----|-----|
| `player_screen` | Fullscreen player root |
| `player_back` | Dismiss / close |
| `player_controls_overlay` | Controller scrim (custom transport Android + iOS) |
| `player_play_pause` | Center transport (custom transport Android + iOS) |
| `player_seek_back` / `player_seek_forward` | ±10s (custom transport Android + iOS) |
| `player_lock` / `player_unlock` | Lock controls + unlock hint |
| `player_quality` / `player_audio` / `player_subtitle` / `player_subtitle_font_size` / `player_speed` | Bottom-row actions |
| `player_quality_sheet` / `player_audio_sheet` / `player_subtitle_sheet` / `player_subtitle_font_size_sheet` / `player_speed_sheet` | In-player sheets |
| `player_resume_primary` / `player_resume_restart` | iOS resume dialog (detail) |

## Device lab matrix (PLAY-06 / PLAY-11 / PLAY-12)

| Scenario | Android | iOS | Where it runs |
|----------|---------|-----|----------------|
| PLAY-12 orientation lock | `play12_*` in `FilmnetPlayerPipOrientationInstrumentedTest` | `testPlay12_*` in `FilmnetPlayerPipOrientationUITests` | Phone AVD / iPhone sim (landscape in player, portrait after exit) |
| PLAY-11 PiP enter/exit | `play11_userLeaveHintEntersPipWhenSupported` | Skipped — manual on physical iPhone | Physical device with PiP enabled |
| PLAY-06 background audio | `play06_pressHomeDuringPlaybackDoesNotCrash` | Skipped — manual on physical iPhone | Physical device; verify audio continues |

**Honest ceiling:** PiP and background audio remain **device-lab** on both platforms; automated tests document skips rather than false passes.

## Honest coverage ceiling (~92%)

| Gap | Why not automated |
|-----|-------------------|
| PLAY-06 PiP / background audio | OS-level; device-specific — see device lab matrix above |
| PLAY-10 VAST pre-roll | Ad network + timing dependent |
| PLAY-11 PiP enter/exit (Android) | Home button / PiP support varies — `play11_*` on physical device |
| PLAY-12 orientation matrix | Phone AVD + `play12_*`; tablet uses separate TABLET-02 battery |
| VOD-02 resume dialog (Android) | Auto-seek via API; no dialog UI |
| Resume dialog (iOS) | Needs content with watch progress > 5s fixture |
| iOS play/pause / seek / sheets on legacy system chrome | Superseded by custom transport tags (`FilmnetPlayerCustomTransportChrome`) |
| Unentitled / locked playback | Billing/packages sandbox |

Automatable gaps above are **documented skips**, not silent holes.
