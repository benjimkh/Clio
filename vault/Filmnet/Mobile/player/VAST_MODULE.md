---
tags:
  - filmnet
  - mobile
aliases:
  - "VAST MODULE"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: player
source_repo: filmnet-kmp
source_path: docs/player/VAST_MODULE.md
source_sha: a84c46f1cc684256dd95f7a8bfc38c7a070301fd0d2ed1dfe5d9392c23d652ff
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# `core:vast` — VAST/VMAP module

**Status:** Living document (2026-05).  
**Gradle module:** `:core:vast` (`core/vast/`)  
**Related:** [`MODULE_BOUNDARIES.md`](../architecture/MODULE_BOUNDARIES.md) · [`core:player`](./PLAYER_MODULE_COMPLETE.md#ad-management-vast--ima)

---

## Purpose

`core:vast` is the **single source of truth** for client-side VAST/VMAP handling in Filmnet KMP:

| Layer | Responsibility |
|--------|----------------|
| **commonMain** | Parse VAST/VMAP XML, fetch tag URLs (Ktor), fire tracking/impression beacons |
| **androidMain** | `VastAdOverlayController` — second ExoPlayer + full-screen overlay on top of main content |
| **appleMain** | Ktor Darwin HTTP client + `NSURLSession` beacons (parsing exported to iOS via `Shared`) |

Playback UI on **iOS** still lives in the local SPM package `packages/ios/VastAdPlayer` (AVPlayer overlay). That package consumes **parsed breaks** from KMP; it does not own the parser anymore.

**Not in scope today:** Google IMA SDK (see `core:player` `AdConfig` — IMA is a separate path). VMAP `<AdTagURI>` wrappers are not followed automatically; fetch the inner URL first, then parse.

---

## Module layout

```text
core/vast/
├── build.gradle.kts
└── src/
    ├── commonMain/kotlin/ir/filmnet/vast/
    │   ├── VastModels.kt          # VastAd, VastBreak, BreakPosition
    │   ├── VastXmlParser.kt       # VAST 2/3/4 + inline VMAP
    │   ├── VastTagLoader.kt       # HTTP fetch + parse
    │   ├── VastBeacons.kt         # expect/actual beacon firing
    │   └── VastBridge.kt          # Stable API for Swift / hosts
    ├── commonTest/.../VastXmlParserTest.kt
    ├── androidMain/kotlin/ir/filmnet/vast/
    │   ├── VastHttpClient.android.kt
    │   ├── VastBeacons.android.kt
    │   └── player/VastAdOverlayController.kt
    └── appleMain/kotlin/ir/filmnet/vast/
        ├── VastHttpClient.apple.kt
        └── VastBeacons.apple.kt
```

### Gradle consumers

| Consumer | Dependency | Usage |
|----------|------------|--------|
| `core:shared` | `api(projects.core.vast)` + `export` on iOS | `SharedVastBridge` in `Shared.framework` |
| `core:player` | `implementation` | `VastParser` delegates to `VastXmlParser` → `AdBreak` |
| `apps:androidMobileApp` | `implementation` | `FilmnetPlayerVastAds` + `VastAdOverlayController` |
| `apps:iosApp` | via `Shared` | `VastKmpMapping` → `VastAdPlayer` SPM |

Legacy duplicates (do not extend): `packages/android:vast-ad-player`, `packages/ios/VastAdPlayer` parser copy.

---

## Data model

```kotlin
data class VastAd(
    val mediaUrl: String,
    val durationSeconds: Double,
    val skipOffsetSeconds: Double?,
    val clickThroughUrl: String?,
    val impressionUrls: List<String>,
    val trackingEvents: Map<String, List<String>>,  // e.g. "start", "firstQuartile", "complete"
)

sealed class BreakPosition {
    data object PreRoll : BreakPosition()
    data object PostRoll : BreakPosition()
    data class MidRoll(val triggerSeconds: Double) : BreakPosition()
}

data class VastBreak(val position: BreakPosition, val ad: VastAd)
```

`BreakPosition.MidRoll` uses **seconds from content start**. End-of-timeline cues (VMAP `timeOffset="end"` or mid-roll at ~full duration) are classified as **post-content** by the overlay when `setContentDurationMs` / `setContentDuration(seconds:)` is set.

---

## Parsing (`VastXmlParser`)

**Entry:** `VastXmlParser.parse(xml: String): List<VastBreak>`

### Supported

| Input | Behavior |
|-------|----------|
| Plain VAST | One or more `<Ad>` blocks → each becomes a **pre-roll** break (stacked pod, played in order). |
| Single-ad VAST | One pre-roll if a `<MediaFile>` URL is found. |
| VMAP with inline `<vmap:VASTAdData>` | Per `<vmap:AdBreak timeOffset="…">`: `start` / `0` → pre-roll; `end` / `100%` → post-roll; `HH:MM:SS` or seconds → mid-roll. |
| Media | First `video/mp4` `<MediaFile>`, else first any-type `<MediaFile>` (HTTP(S) URL). |
| Metadata | `<Duration>`, `skipoffset`, `<Impression>`, `<Tracking event="…">`, `<ClickThrough>` (CDATA or plain URL). |

### Limits

- **No** VMAP `<AdTagURI>` chain — resolve that URL with `VastTagLoader.fetchXml` first.
- **No** VAST wrapper / ad pod XML beyond multiple top-level `<Ad>` on plain VAST.
- **No** wrapper/redirect ad systems; regex-based parser (not a full DOM).
- Skip offset as **percentage** is ignored (`skipOffsetSeconds = null`).

**Tests:** `core/vast/src/commonTest/.../VastXmlParserTest.kt`

---

## Tag loading (`VastTagLoader`)

```kotlin
suspend fun fetchXml(tagUrl: String): Result<String>
suspend fun loadBreaks(tagUrl: String): Result<List<VastBreak>>
```

- Default HTTP client: **OkHttp** (Android), **Darwin** (Apple).
- Timeouts: **5 seconds** (connect + request), aligned with iOS `URLSession` in `VideoPlayer`.
- On failure: `Result.failure` — callers must treat as “no ads” (see [Error handling](#error-handling-fail-open)).

---

## Beacons (`VastBeacons`)

```kotlin
VastBeacons.fire(url)
VastBeacons.fireAll(urls)
```

| Platform | Implementation |
|----------|----------------|
| Android | Background thread pool, `HttpURLConnection` GET |
| Apple | `NSURLSession.sharedSession.dataTask` |

Fired automatically by `VastAdOverlayController` (impression on start; quartiles during playback; `complete` on end; `clickTracking` on click-through). iOS `VASTAdPlayer` fires the same event names from Swift.

---

## Stable bridge (`VastBridge`)

For native hosts exported through **`Shared`**:

```kotlin
object VastBridge {
    fun parseXml(xml: String): List<VastBreak>
    suspend fun loadBreaksFromTag(tagUrl: String): List<VastBreak>  // empty list on failure
}
```

**Swift names:** `SharedVastBridge`, `SharedVastBreak`, `SharedVastAd`, `SharedBreakPositionPreRoll`, etc.

---

## Playback architecture

```mermaid
flowchart TB
    subgraph kmp ["core:vast (KMP)"]
        Tag[VastTagLoader.loadBreaks]
        Parse[VastXmlParser.parse]
        Tag --> Parse
        Parse --> Breaks[List of VastBreak]
    end

    subgraph android ["Android"]
        Breaks --> Overlay[VastAdOverlayController]
        Overlay --> AdExo[Ad ExoPlayer + overlay]
        ContentA[Content ExoPlayer] --> Overlay
    end

    subgraph ios ["iOS"]
        Breaks --> Map[VastKmpMapping]
        Map --> SPM[VASTAdPlayer SPM]
        SPM --> AdAV[Ad AVPlayer + overlay]
        ContentI[Content AVPlayer] --> SPM
    end
```

**Rule:** Only **one linear ad** at a time. Mid-roll polling pauses while an ad is active so pod creatives do not overlap.

---

## Android: `VastAdOverlayController`

**Package:** `ir.filmnet.vast.player`  
**Requires:** `Context`, content `ExoPlayer`, `ViewGroup` parent (full-screen host — see `FilmnetPlayerScreen` `FrameLayout`).

### Lifecycle

1. Set `listener`.
2. `load(scope, vastUrl)` — fetches + parses tag; starts pre-roll chain.
3. On pre-roll complete/skip/error → listener `onPreRollComplete` / `onPreRollSkipped` / `onAdError`.
4. Host starts main content; call `startMidRollMonitoring()`.
5. `setContentDurationMs(duration)` when content duration is known (important for end cues).
6. On content `STATE_ENDED` → `playPostRollIfAvailable()`.
7. `release()` on player teardown.

### Listener

| Callback | When |
|----------|------|
| `onAdStarted` | Ad creative visible |
| `onPreRollComplete` / `onPreRollSkipped` | Pre-roll pod finished |
| `onAdError` | Tag fetch/parse failed, empty breaks, or unrecoverable pre-roll failure |
| `onContentPauseRequested` | Mid-roll starting |
| `onContentResumeRequested` | Mid-roll done |
| `onPostRollComplete` | Post-roll / end-cue chain finished |

### App wiring

| File | Role |
|------|------|
| `FilmnetPlayerVastAds.kt` | Compose side-effects: pause content when tag present, map listener → play content |
| `FilmnetPlayerScreen.kt` | `FrameLayout` player host, `vastUrl` from `VideoDetailPlayerRequest` |
| `VideoDetailPlayerBridge.kt` | Passes `vastUrl` from detail → fullscreen player |

---

## iOS: KMP parse + `VastAdPlayer` playback

| File | Role |
|------|------|
| `VastKmpMapping.swift` | `SharedVastBridge.parseXml` → `[VASTBreak]` for SPM |
| `VideoPlayer.swift` | Fetches tag URL (5s), parses via KMP, `VASTAdPlayer.load(breaks:…)` |
| `packages/ios/VastAdPlayer/` | AVPlayer overlay, schedule, skip UI, mid/post-roll (unchanged playback engine) |

After KMP changes: `./apps/iosApp/build-framework.sh`

---

## `core:player` integration

`ir.filmnet.player.ads.VastParser` is a thin adapter for the older `AdBreak` model:

```kotlin
VastParser.parse(vastXml: String): Result<List<AdBreak>>
```

Use this from shared player config / future `PlayerInterface` work. **Fullscreen apps** should prefer `VastBridge` or platform overlay APIs above.

`AdConfig.vastTagUrl` remains the string field on navigation/player requests (from API `vast_url`).

---

## Error handling (fail open)

Design: **never block main content indefinitely** because ads failed.

| Failure | Android | iOS |
|---------|---------|-----|
| Tag HTTP error / timeout (~5s) | `onAdError` → `finishPreRoll` → `player.play()` | `vastAdPlayerDidFailToLoad` → `startContentPlayback()` |
| Empty parse result | Same | Same |
| Pre-roll media error | Next pre-roll in pod, else `onAdError` | Same in `VASTAdPlayer` |
| Mid-roll media error | `onContentResumeRequested` | `vastAdPlayerRequestContentResume` |

`startPlayback()` / Android pause gate respects `isWaitingForPreRoll` until one of the above fires.

### Known gaps (fix if you hit them)

- **iOS:** `setupVASTAds` returns early on malformed `vastUrl` without calling `vastAdPlayerDidFailToLoad` → can leave `isWaitingForPreRoll == true`.
- **Android:** If `vastUrl` is set but `playerContainer` never attaches, load never runs while content stays paused.

---

## End-to-end flow (detail screen → player)

```text
videoContentDetail API
    └── vast_url on playback / HLS response
            └── VideoDetailPlayerRequest.vastUrl (Android)
            └── LandscapePlayerWrapper.vastUrl (iOS)
                    └── core:vast fetch + parse
                            └── platform overlay plays breaks
                                    └── main HLS plays
```

---

## Testing

```bash
./gradlew :core:vast:testDebugUnitTest
```

Add XML fixtures to `commonTest` when extending the parser. Manual QA: tag timeout, 404 tag, empty VAST, multi-`<Ad>` pre-roll pod, VMAP pre/mid/post.

---

## Legacy packages

| Path | Status |
|------|--------|
| `packages/android:vast-ad-player` | Superseded by `core:vast`; still in `settings.gradle.kts` — do not add features |
| `packages/ios/VastAdPlayer` | **Playback** still used; `VASTParser.swift` is fallback only — production path uses `VastKmpMapping` |

---

## Future work

- Wire `VastBridge.loadBreaksFromTag` on iOS (single fetch path).
- Close fail-open gaps (invalid URL, null overlay host).
- Optional Google IMA alongside custom VAST (`VastFeatureFlags.useGoogleIma` existed in Filmnet Old — not ported).
- tvOS: export is configured; overlay wiring TBD.
- Deprecate/remove legacy `packages/*` once all targets use `core:vast`.
