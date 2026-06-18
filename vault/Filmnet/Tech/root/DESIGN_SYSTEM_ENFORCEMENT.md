---
tags:
  - filmnet
  - tech
aliases:
  - "DESIGN SYSTEM ENFORCEMENT"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/standards/DESIGN_SYSTEM_ENFORCEMENT.md
source_sha: d50a1762a23dfdfb753b05a56a9880a99c45726e1e643f2a68f1ca13c71c7289
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Design system enforcement (icons, theme, spacing, typography)

**Status:** Living document (2026-05).

Filmnet apps must use **`designSystem/*` modules** as the single source of visual tokens. Platform wrappers (`FilmnetTheme`, `FilmnetSpacing`, `FilmnetMobileColors`, `.filmnetTypography`) are **thin bridges** over Shared/KMP — not alternate palettes.

---

## Module map

| Token | Gradle module | Android app usage | iOS app usage |
|-------|---------------|-------------------|---------------|
| Colors / theme | `:designSystem:theme` | `FilmnetMobileColors` → `ColorScheme` / `GrayShades` | `FilmnetTheme.Colors` → `ColorScheme` / `GrayShades` via Shared |
| Sizing | `:designSystem:sizing` | `spacing.*`, `Size`, `layout.*` (+ optional `*Dp` in `ui/designsystem/`) | `FilmnetSpacing`, `FilmnetCornerRadius`, `FilmnetSize`, `WidgetLayout.shared` via Shared |
| Typography | `:designSystem:typography` | `MaterialTheme(typography = FilmnetTypography)` | `.filmnetTypography(TextStyle)` → `TypographyScale` via Shared |
| Icons / brand images | `:designSystem:icons` | `filmnetImagePainter` / `filmnetIconPainter` in `ui/designsystem/` | `FilmnetAssets` / `FilmnetIconView` via Shared |

Future **theme management** (light/dark, dynamic palettes) will live in `:designSystem:theme` (`ThemeManager`); apps should not implement parallel preference stores.

---

## Android (`apps/androidMobileApp`)

### Colors
- Use **`FilmnetMobileColors`** only in composables (maps to `ir.filmnet.theme.domain.ColorScheme`).
- Do **not** use `Color(0xFF…)` in `ir/filmnet/ui/**` (except `ui/theme/FilmnetMobileColors.kt`).

### Spacing
- Use **`Spacing.*.dp`**, **`CornerRadius.*.dp`**, **`Size.*.dp`** from `designSystem/sizing` (`ir.filmnet.sizing.spacing`, `ir.filmnet.sizing.Size`).
- Use **`WidgetLayout`**, **`ProfileLayout`**, etc. from `ir.filmnet.sizing.layout` for component dimensions — not per-feature constants files.
- Prefer **`ir.filmnet.ui.designsystem.*Dp`** helpers when the same token is reused many times.
- Avoid magic numbers like `padding(8.dp)` / `padding(16.dp)` in feature UI.
- **Layout-only** dimensions (poster widths, slider hero height, `160.dp` strip cards) may stay as named `private val` constants; do not use raw literals inline in composables.
- Legacy off-scale values have **exact** tokens in `Spacing.kt` / `Size.kt`: `compact=10`, `dense=14`, `relaxed=18`, `loose=28`, `inset=6`, `micro=3`, `hairline=1`, `scrubThumb=9`, `borderEmphasis=2.5`, `iconDense=14`, `avatarSmall=28`, etc. Do not round to the main scale.
- Files that import `androidx.compose.ui.geometry.Size` should alias design-system size: `import ir.filmnet.sizing.Size as FilmnetSize`.

### Typography
- Root: **`MaterialTheme(typography = FilmnetTypography)`** in `MainActivity`.
- Screen text: **`MaterialTheme.typography.*`** — do not set raw `fontSize = N.sp` for product chrome.

### Icons / images
- Use **`filmnetImagePainter(FilmnetImage.LOGO)`** / **`filmnetIconPainter(FilmnetIcon.…)`** from `ui/designsystem/FilmnetDesignAssets.kt`.
- Do **not** import **`ir.filmnet.icons.R`** in app UI (Detekt `ForbiddenImport`).
- Add new vectors under **`designSystem/icons/src/androidMain/res`** and extend **`FilmnetAndroidDrawables.kt`**.

Tab bar vectors currently live under `apps/androidMobileApp/.../res/drawable` — migrate to `:designSystem:icons` when adding `FilmnetIcon` entries.

---

## iOS (`apps/iosApp`)

### Colors
- **`Theme.swift`** reads **`ColorScheme.companion`** / **`GrayShades.companion`** from Shared — no hex literals in `FilmnetTheme.Colors`.

### Spacing
- **`Spacing.swift`** mirrors **`Spacing.shared`** — use `FilmnetSpacing.*` / `FilmnetCornerRadius.*` / `FilmnetWidgetSpacing.*` in views.
- Widget rows may use **`HomeWidgetLayoutMetrics`** (reads `Spacing.shared` for gutters; fixed tile sizes match Android `WidgetFeed` constants).

### Typography
- **`Typography.swift`** maps app `TextStyle` → **`Shared.TextStyle`** and sizes from **`TypographyScale.shared`**.
- Prefer **`.filmnetTypography(.bodyMedium)`** over `.font(.system(size: …))` for product UI.

### Icons / images
- Use **`Shared.FilmnetAssets.Images.shared.logo.image`**, **`FilmnetIconView`**, **`FilmnetImageView`** — not `Image("FilmnetLogo")` string assets in feature code.

After Kotlin changes: **`./apps/iosApp/build-framework.sh`**.

---

## CI / pre-commit

| Check | Command |
|-------|---------|
| Detekt (incl. design rules on Android app) | `./gradlew detektAll` |
| Shell verification (Android + iOS sources) | `./gradlew verifyDesignSystem` |
| Pre-commit bundle | `./gradlew preCommitVerification` |

Config: root **`detekt.yml`** + **`detekt-design-system.yml`** (merged for `:apps:androidMobileApp` — `ForbiddenImport` for `ir.filmnet.icons.R`). Raw colors and logo assets are enforced by **`scripts/verify-design-system.sh`**.

---

## Core modules (single source of truth)

Apps depend on **`:core:shared`**, which `api`/`export`s these modules. Do not duplicate their concerns in app code.

| Module | Responsibility |
|--------|----------------|
| `:core:network` | Ktor client, API wiring |
| `:core:models` | Shared DTOs / domain models |
| `:core:storage` | Preferences / local storage |
| `:core:session` | Session lifecycle |
| `:core:auth` | Auth APIs, tokens, profile |
| `:core:localization` | `LanguageManager`, string keys |
| `:core:validation` | Input validation |
| `:core:accessibility` | Accessibility helpers |
| `:core:analytics` | Analytics events |
| `:core:imagecache` | Image loading/cache |
| `:core:player` | Playback abstractions |
| `:core:download` | Offline downloads (Android/iOS) |

Design tokens: **`:designSystem:theme`**, **`:designSystem:typography`**, **`:designSystem:sizing`**, **`:designSystem:icons`**.

---

## Related docs

- [CODING_STANDARDS.md](CODING_STANDARDS.md) — Design System Standards section
- [DEVELOPMENT_GUIDELINES.md](../DEVELOPMENT_GUIDELINES.md) — Hub
- [development/ANDROID_MOBILE_GUIDE.md](development/ANDROID_MOBILE_GUIDE.md) · [development/IOS_DEVELOPMENT.md](development/IOS_DEVELOPMENT.md) — Platform design system usage
- [DETEKT_GUIDE.md](DETEKT_GUIDE.md) — Detekt + hooks
- [theme/THEME_MANAGER_GUIDE.md](theme/THEME_MANAGER_GUIDE.md) — future theme switching
