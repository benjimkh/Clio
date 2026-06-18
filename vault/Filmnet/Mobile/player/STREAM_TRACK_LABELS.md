---
upstream_removed_at: 2026-06-10T11:49:16+00:00
tags:
  - filmnet
  - mobile
aliases:
  - "STREAM TRACK LABELS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: player
source_repo: filmnet-kmp
source_path: docs/player/STREAM_TRACK_LABELS.md
source_sha: b63d5bc832bb859c5ced3aaa0664f5aa3f31d3726c917edd9014f5480da38ecc
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: removed
clio_mirror: true
---

> ⚠ Removed from upstream repo (2026-06-10T11:49:16+00:00)

# Stream track labels & content accessibility flags

Canonical reference for **Filmnet-specific HLS language tags**, **in-player track menu labels**, and **content-detail flags** related to deaf/hard-of-hearing subtitles, silent film, and original titles.

**Legacy source:** Indra app `ArmouryMediaUtils.kt` (player) and `Video.kt` (content flags).  
**KMP implementation:** `core/player` + platform player UI (Android Compose, iOS `VideoPlayer.swift`).

---

## Filmnet HLS language tags (not real locales)

Filmnet encoders reuse ISO-like two-letter tags for **internal meaning**. Do **not** map them with standard BCP-47 tables (Telugu, Tatar, Maithili, etc.).

| Manifest `LANGUAGE` | Real ISO meaning (ignored) | Filmnet meaning | Persian UI label (FA) | English UI label (EN) |
|---------------------|----------------------------|-----------------|------------------------|------------------------|
| `mai` | Maithili | **Default / original audio** track | پیش فرض | Default |
| `te` | Telugu | **English SDH** (subtitles for deaf/HoH) | انگلیسی (مخصوص ناشنوایان) | English (SDH) |
| `tt` | Tatar | **Persian SDH** | فارسی (مخصوص ناشنوایان) | Persian (SDH) |

**Constants:** `FilmnetStreamTrackLanguageCodes` in  
`core/player/src/commonMain/kotlin/ir/filmnet/player/tracks/FilmnetStreamTrackLanguageCodes.kt`

**Resolution logic:** `FilmnetPlayerTrackLabelResolver` (same file). Unit tests:  
`core/player/src/commonTest/kotlin/ir/filmnet/player/tracks/FilmnetPlayerTrackLabelResolverTest.kt`

### Platform wiring

| Platform | Audio menu | Subtitle menu |
|----------|------------|---------------|
| **Android** | `resolveAndroidAudioTrackDisplayLabel()` → `FilmnetPlayerScreen.kt` | `resolveAndroidSubtitleTrackDisplayLabel()` → `FilmnetPlayerScreen.kt` |
| **Android locale fallback** | `Locale(code).getDisplayName(Locale("fa"))` for normal tags (legacy `ArmouryMediaUtils` parity) | Same |
| **iOS audio** | `PlayerAudioTrackPersianLabel.swift` + `PlayerTrackLabelBridge.swift` (Shared KMP resolver) | `PlayerSubtitleTrackPersianLabel.swift` — legacy tags checked **before** BCP-47 map |

### Localization keys

Add or change user-visible track labels only via:

| `StringKey` | Resource id |
|-------------|-------------|
| `StringKey.Player.AudioTrackDefault` | `player_audio_track_default` |
| `StringKey.Player.SubtitleEnglishDeaf` | `player_subtitle_english_deaf` |
| `StringKey.Player.SubtitlePersianDeaf` | `player_subtitle_persian_deaf` |

Files: `core/localization/.../StringKey.kt`, `PersianStrings.kt`, `EnglishStrings.kt`.

---

## Content API flags (detail, search, posters)

These come from the video `flag` comma-separated field on content models.

| Flag token | Persian label (detail / search) | Where shown |
|------------|----------------------------------|-------------|
| `has_deaf_subtitle` | زیرنویس مخصوص ناشنوایان | Detail flags row, search filters |
| `silent_film` | فیلم صامت | Detail flags, poster pill (`WidgetPosterBadgeAssets`) |
| `has_subtitle` | زیرنویس | Detail flags (standard subtitles) |

**Catalog:** `features/search/.../ContentFlagStaticCatalog.kt`  
**Android detail UI:** `VideoContentDetailFlagTokens.kt`, `VideoContentDetailTagsAndFlagsSection.kt`  
**iOS detail UI:** `ContentFlagLabel.swift`, `TagsAndFlagsSection.swift`

Legacy detail screens also had dedicated rows for deaf subtitle and silent film (icon + title). KMP uses the unified flags chip row with the same tokens and labels.

---

## Original title (`original_name`)

**Not** an HLS tag. API field `original_name` on content/episodes — English or original-language title shown under the Persian primary title.

| Layer | Location |
|-------|----------|
| Model | `core/models/.../Content.kt`, `EpisodeDetail.kt` |
| Android display rules | `TitleSectionDisplayLogic.kt` |
| iOS display rules | `TitleSection.swift` (episode pages use series `original_name`, not episode line) |

There is **no** legacy string «زبان اصلی» in the old app. Closest equivalents:

- **`mai` audio tag** → in-player label **پیش فرض** (default/original audio).
- **`original_name`** → secondary title line on the detail page.

---

## Manual QA checklist

1. **Persian SDH stream** — subtitle menu shows **فارسی (مخصوص ناشنوایان)** for `tt`, not «تاتار» or a generic code.
2. **English SDH stream** — subtitle menu shows **انگلیسی (مخصوص ناشنوایان)** for `te`, not «تلوگو».
3. **Multi-audio with default track** — audio menu shows **پیش فرض** for `mai`.
4. **Content with `has_deaf_subtitle`** — detail flags include **زیرنویس مخصوص ناشنوایان**.
5. **Content with `silent_film`** — detail flag + silent-film poster pill where applicable.
6. **Regression** — normal tags (`fa`, `en`, …) still show Persian locale names on Android and BCP-47 names on iOS.

See also **PLAY-08** / **PLAY-13** in [QA_UI_TEST_SCENARIOS.md](../testing/QA_UI_TEST_SCENARIOS.md).

---

## Related docs

- [PLAYER_FEATURES.md](../../core/player/PLAYER_FEATURES.md) — HLS overview + link here
- [IOS_DEVELOPMENT.md](../development/IOS_DEVELOPMENT.md) — iOS player surfaces
- [ANDROID_MOBILE_GUIDE.md](../development/ANDROID_MOBILE_GUIDE.md) — Android player surfaces
- [LOCALIZATION_GUIDE.md](../localization/LOCALIZATION_GUIDE.md) — adding/changing strings
