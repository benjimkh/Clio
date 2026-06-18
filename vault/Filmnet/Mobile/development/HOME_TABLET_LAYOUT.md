---
tags:
  - filmnet
  - mobile
aliases:
  - "HOME TABLET LAYOUT"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/HOME_TABLET_LAYOUT.md
source_sha: 95c8ed14e90a308f603787eb3cd50cfed1dcfe483d316cfdaf70d39dfc60749b
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Home tablet layout (device-gated)

**Hub:** [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md)  
**Sizing SSOT:** [designSystem/sizing/README.md](../../designSystem/sizing/README.md)  
**Boundaries:** [MODULE_BOUNDARIES.md](../architecture/MODULE_BOUNDARIES.md)

Filmnet uses **tablet expanded** presentation on tablet-class devices when the window is large enough and landscape. Otherwise (phone device, tablet portrait, or split-screen) → **phone** presentation.

## Device mode vs window metrics (important)

| Concept | What drives it | Used for |
|---------|----------------|----------|
| **Device class** | `isTabletClassDevice()` (iPad, Android tablet / sw600dp) | Eligible for expanded UI; rotation allowed |
| **Expanded presentation** | `usesTabletExpandedPresentation(device, width, height)` | Navigation rail, tablet home widgets, 3-col categories |
| **Window metrics** | Current window `screenWidthDp` / `screenHeightDp` | Expanded gate + shelf density / hero height |

**Expanded** when all are true: tablet device, **landscape** (`width > height`), window **width ≥ 600dp** (split-screen below → phone UI).

A **phone** in landscape stays phone layout. A **tablet in portrait** or **narrow multi-window** uses phone layout (bottom tabs, phone home, 2-col categories).

---

## Module map (KMM)

| Layer | Module / path | Responsibility |
|--------|----------------|----------------|
| **Tokens + math** | `designSystem/sizing` | `WidgetLayout`, `HomeWidgetLayout`, `LayoutMode` |
| **Device class** | `designSystem/sizing` | `expect/actual isTabletClassDevice()` (sw600dp / iPad idiom) |
| **Resolved state** | `designSystem/sizing` | `HomeLayoutSnapshot`, `HomeLayoutResolver.resolve()` |
| **ViewModels** | `features/home` | Widget list, pagination — **unchanged** |
| **Android UI** | `apps/androidMobileApp` | `WidgetLayoutContext` (Compose bridge), `HomeShelfContainer`, widget rows |
| **iOS UI** | `apps/iosApp` | `WidgetLayoutContext` (Swift bridge), `HomeShelfContainer`, `WidgetView` |

**Dependency rule:** `designSystem/sizing` does not depend on `apps/*` or `features/*`. Apps depend on sizing via `:core:shared` export or direct `implementation(projects.designSystem.sizing)` on Android.

---

## When expanded tablet UI is active

| Platform | Device class | Expanded window |
|----------|--------------|-----------------|
| **Android** | `isTabletClassDevice()` | Landscape + `screenWidthDp ≥ 600` (activity window; split-screen shrinks width) |
| **iOS** | iPad idiom | Same rule via `AppShellPolicy` / `HomeLayoutResolver` |

**Portrait on tablet** → phone UI. **Split-screen** with narrow width → phone UI. **Landscape full window** → rail + tablet home.

---

## Tablet app shell (navigation + rotation)

**SSOT:** `designSystem/sizing` → `AppShellPolicy` + `usesTabletExpandedPresentation`. Re-resolve when window size or orientation changes.

| Rule | Phone / compact window | Expanded tablet window |
|------|------------------------|-------------------------|
| `usesTabletNavigationChrome` | Bottom tab bar | Rail / sidebar |
| `allowsAppRotation` | Portrait only (phone device) | Portrait + landscape (tablet device) |
| `reservesBottomTabBarInset` | Yes | No |

| Platform | Tablet shell | Phone shell |
|----------|--------------|-------------|
| **Android** | [M3 navigation rail](https://m3.material.io/components/navigation-rail): `FilmnetTabletNavigationRail`, Filmnet logo above Search (landscape expanded only), theme `ColorScheme` roles, `VerticalDivider`, 24dp icons, always-show labels | Brand floating capsule `FloatingTabBar` (custom chrome) |
| **iOS** | [HIG sidebar](https://developer.apple.com/design/human-interface-guidelines/sidebars): `TabView` + `.sidebarAdaptable`, `FilmnetMainTabChromeAppearance` | [HIG tab bar](https://developer.apple.com/design/human-interface-guidelines/tab-bars): bottom `TabView` |

**Material (Android tablet):** `MainActivity` maps Filmnet tokens → `darkColorScheme` (`primary`, `onSurfaceVariant`, `secondaryContainer`, `outlineVariant`). Rail uses `NavigationRailItemDefaults` (indicator pill, unselected `onSurfaceVariant`). Home tab selected state uses `primary` (brand).

**HIG (iOS):** Three top-level `Label` + SF Symbol tabs; `secondaryLabel` / accent tint via `UITabBarAppearance` (stacked, inline, compact — covers sidebar rows). `sidebarAdaptable` picks sidebar vs tab bar by size class.

**Orientation:** Android tablet `FULL_SENSOR` (portrait → phone UI); phone `USER_PORTRAIT`. iOS tablet allows portrait + landscape. Player still locks landscape.

**Code:** `FilmnetMaterialNavigationChrome.kt`, `MainTabNavigation.kt`, `FilmnetMainTabChromeAppearance.swift`. Shell layout: single `Row` (rail + divider + main).

---

## Resolution flow

```text
isTabletClassDevice()     screenWidth/Height dp
        │                           │
        └──────────┬────────────────┘
                   ▼
     usesTabletExpandedPresentation()  →  Phone vs Tablet [LayoutMode]
                   ▼
        HomeLayoutResolver.resolve()  →  HomeLayoutSnapshot
                   │
       ┌───────────┴───────────┐
       ▼                       ▼
 Android ProvideWidgetLayoutContext (tab shell)   iOS .provideWidgetLayoutContext (MainTabView)
       │                       │
       ▼                       ▼
 LocalWidgetLayoutContext      Environment.widgetLayoutContext
       │                       │
       ▼                       ▼
 Widget rows + HomeShelfContainer   WidgetView + HomeShelfContainer
```

---

## Tablet vs phone (home widgets)

| Widget | Phone | Tablet |
|--------|-------|--------|
| **MainSlider** | Full width; height = width / 0.86 | Full width; **landscape** ≈ **70%** window height; **portrait** capped (400dp max, ≤44% height) |
| **Poster** | Full width strip | Full width strip |
| **Regular / Promoted carousel** | ~3.5 tiles visible | Portrait ~4.5, landscape ~6 |
| **Category carousel** | ~2.15 tiles | Portrait ~3.2, landscape ~4 |
| **Vitrine** | ~2.1 tiles | Portrait ~3.2, landscape ~4.5 |
| **Promoted** | Wide card + fixed peek | Portrait: same as phone on **content width**; **landscape: 2 tiles + 20% peek** |
| **Continue watching** | Horizontal strip (160dp cards) | **2× grid** (portrait) / **3× grid** (landscape) |
| **Categories tab** | **2-column** category banner grid | **3-column** grid (`CategoryLayout.categoriesGridColumnCount`) |
| **Category detail videos** | **2-column** carousel-sized tiles | **~5–6 columns** (home carousel tile width + derived count) |
| **Other rows** | Phone sizing | Shelf width capped (1200dp), centered via `HomeShelfContainer` |

---

## Key APIs (KMP)

| API | Package |
|-----|---------|
| `isTabletClassDevice()` | `ir.filmnet.sizing.layout` (expect/actual) |
| `usesTabletExpandedPresentation(...)` | `ir.filmnet.sizing.layout` |
| `HomeLayoutResolver.resolve(...)` | `ir.filmnet.sizing.layout` |
| `HomeLayoutSnapshot` | `ir.filmnet.sizing.layout` |
| `HomeWidgetLayout.carouselItemWidthDp(...)` | `ir.filmnet.sizing.layout` |
| `CategoryLayout.categoriesGridColumnCount(isTabletDevice)` | `ir.filmnet.sizing.layout` |

### Android bridge

- `ir.filmnet.ui.home.ProvideWidgetLayoutContext { }` — install once at tab shell
- `LocalWidgetLayoutContext` / `widgetLayoutContext()`
- `HomeShelfContainer`, `homeCarouselItemWidth()`, …

### iOS bridge

- `View.provideWidgetLayoutContext(screenWidth:screenHeight:)` — install once at `MainTabView`
- `@Environment(\.widgetLayoutContext)`
- `HomeShelfContainer { ... }`

---

## What not to put in apps

- Do **not** duplicate carousel/vitrine divisors in `apps/*` — extend `WidgetLayout` / `HomeWidgetLayout`.
- Use `usesTabletExpandedPresentation()` (device + window) for shell and `LayoutMode` — not `isTabletClassDevice()` alone. Phones never expand; tablets in portrait or split-screen use phone presentation.
- Do **not** add home layout rules to `HomeViewModel` — presentation only.

---

## After KMP sizing changes

```bash
./apps/iosApp/build-framework.sh
# or
./gradlew :core:shared:linkDebugFrameworkIosSimulatorArm64
```

---

## QA checklist

- [x] Android tablet **landscape expanded** (sw ≥ 600, width ≥ 600dp): rail + tablet shelves — `FilmnetTabletLayoutInstrumentedTest` + unit tests
- [x] Android tablet **portrait / split-screen**: phone home (bottom bar) — `TabletPresentationPolicyTest`
- [x] Android phone: phone home only — `TabletPresentationPolicyTest` + phone UI tests
- [ ] iPad: tablet home landscape expanded + portrait phone presentation — manual / `FilmnetTabletLayoutUITests` 🔲
- [ ] iPhone: phone home only — manual
- [ ] RTL: centered shelves and carousels behave correctly — manual
- [x] Initial load: tablet-shaped skeleton when `LayoutMode.Tablet` — `HomeTabScreen` / `HomeTabletFeedSkeletonLoader`
- [x] Continue Watching grid when expanded tablet; horizontal strip on phone — `ContinueWatchingWidget` + layout tests

---

## Related

- [ANDROID_MOBILE_GUIDE.md](./ANDROID_MOBILE_GUIDE.md) — shimmer, layering  
- [IOS_DEVELOPMENT.md](./IOS_DEVELOPMENT.md) — framework rebuild  
- [AI_AGENTS.md](./AI_AGENTS.md) — MVVM, no logic in composables
