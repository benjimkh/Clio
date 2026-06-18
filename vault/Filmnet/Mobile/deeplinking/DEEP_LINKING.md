---
tags:
  - filmnet
  - mobile
aliases:
  - "DEEP LINKING"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: deeplinking
source_repo: filmnet-kmp
source_path: docs/deeplinking/DEEP_LINKING.md
source_sha: 4bbd8b528225cfd6f98bb1af830fd84493984ae1e42c20a027e6e4b36bf66094
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Deep linking — Filmnet KMP

This document describes how **universal links**, **custom URL schemes**, and **payment-gateway (IPG) return URLs** work in the Filmnet mobile apps. Parsing is **shared in Kotlin**; Android and iOS only map parsed targets to UI routes.

**Legacy reference:** Filmnet Old (`indra`) used Navigation deep links on splash/packages/cinema fragments and `android://filmnet.ir` checkout callbacks. The KMP apps preserve that behavior with a single parser in `core:models`.

---

## Table of contents

1. [Architecture](#architecture)
2. [Supported URLs](#supported-urls)
3. [KMP layer (`AppDeepLink`)](#kmp-layer-appdeeplink)
4. [Parser rules and edge cases](#parser-rules-and-edge-cases)
5. [Payment return (IPG) flow](#payment-return-ipg-flow)
6. [Android](#android)
7. [iOS](#ios)
8. [Server configuration](#server-configuration)
9. [Sharing content URLs](#sharing-content-urls)
10. [Testing](#testing)
11. [Adding a new deep link](#adding-a-new-deep-link)
12. [Troubleshooting](#troubleshooting)

---

## Architecture

Incoming URLs are never parsed in platform UI code. The pipeline is:

```mermaid
flowchart LR
  subgraph ingress [Ingress]
    A[Android MainActivity ACTION_VIEW]
    B[iOS onOpenURL / Universal Link]
  end
  subgraph kmp [core:models]
    P[AppDeepLinkParser.parse]
    D[AppDeepLink sealed class]
  end
  subgraph bridge [Platform bridge]
    AC[FilmnetDeepLinkCoordinator]
    IC[DeepLinkCoordinator]
  end
  subgraph ui [UI shell]
    AR[FilmnetRoute / NavigationDestination]
    NAV[NavHost / HomeView stack]
  end
  A --> P
  B --> P
  P --> D
  D --> AC
  D --> IC
  AC --> AR
  IC --> NAV
  AR --> NAV
```

**Deferred handling:** If a URL arrives before splash/auth finishes, the platform coordinator stores it and replays once `isShellReady` is true (Android: `FilmnetDeepLinkCoordinator`; iOS: `DeepLinkCoordinator`).

| Layer | Location | Responsibility |
|-------|----------|----------------|
| Parse | `core/models/.../deeplink/AppDeepLinkParser.kt` | String → `AppDeepLink` |
| Model | `AppDeepLink.kt` | UI-agnostic targets |
| Decode | `AppDeepLinkUri.kt` | Percent-encoding for path/query |
| Share URLs | `WebContentShareUrl.kt` | Build canonical `https://filmnet.ir/contents/…` |
| Android ingress | `MainActivity.kt` | `ACTION_VIEW` + non-null `intent.data` |
| Android bridge | `FilmnetDeepLinkCoordinator.kt` | `AppDeepLink` → `FilmnetRoute` / tab actions |
| Android consume | `FilmnetSessionDeepLinkEffects.kt` | Apply pending action after shell ready |
| iOS ingress | `iOSApp.swift` | `.onOpenURL`, `.onContinueUserActivity` |
| iOS bridge | `DeepLinkCoordinator.swift` | `AppDeepLink` → `PendingRoute` |
| iOS consume | `HomeView.swift` | Append to `NavigationPath` |

---

## Supported URLs

### Universal links (HTTPS)

Host must be `filmnet.ir` or `www.filmnet.ir` (www is stripped). Scheme: `https` or `http`.

| URL pattern | `AppDeepLink` | In-app result |
|-------------|---------------|---------------|
| `https://filmnet.ir/` | `OpenApp` | Home tab, clear home stack |
| `https://filmnet.ir/home` | `OpenApp` | Same |
| `https://filmnet.ir/profile` | `Profile` | Profile hub (if profile selected) |
| `https://filmnet.ir/contents/{uuid}` | `ContentDetail` | Video content detail |
| `https://filmnet.ir/contents/{uuid}/{slug}` | `ContentDetail` | Slug ignored; UUID routes |
| `https://filmnet.ir/packages?code={coupon}` | `Packages` | Packages + prefilled coupon |
| `https://filmnet.ir/packages/{segment}` | `Packages` | **No** purchase ref on HTTPS (segment ignored for IPG) |
| `https://filmnet.ir/cinemaOnline/{uuid}` | `CinemaOnline` | Cinema ticket flow |
| `https://filmnet.ir/cinemaOnline/{uuid}/{ref}` | `CinemaOnline` | Ref ignored on HTTPS |
| `https://filmnet.ir/category/{uuid}` | `CategoryDetail` | Category detail |
| `https://filmnet.ir/category/{uuid}/{slug}` | `CategoryDetail` | Slug ignored; UUID routes |
| `https://filmnet.ir/person/{uuid}` | `PersonDetail` | Artist / person detail |
| `https://filmnet.ir/continue-watching` | `ContinueWatching` | Continue watching section |
| `https://filmnet.ir/video-contents?{query}` | `ApiListing` | Filtered video list (push `get_by_filter` parity) |
| `https://filmnet.ir/persons?{query}` | `ArtistsListing` | Paginated artists list |

### Custom schemes (checkout / legacy)

Authority is always `filmnet.ir`. These schemes are registered on both platforms:

| Scheme | Typical use |
|--------|-------------|
| `android` | Android IPG return (Play / bank) |
| `ios` | iOS IPG return |
| `app` | Shared / alternate checkout return |
| `filmnet` | Legacy offline list only (see below) |

Same paths as HTTPS, plus **purchase reference** path segments (see [Purchase references](#purchase-references)).

Examples:

```
android://filmnet.ir/home
ios://filmnet.ir/profile
app://filmnet.ir/packages/purchase-ref-123
android://filmnet.ir/contents/{uuid}/{purchaseReferenceId}
android://filmnet.ir/cinemaOnline/{uuid}/{purchaseReferenceId}
```

### Legacy offline downloads

Not hosted on `filmnet.ir`:

```
filmnet://offlinevideolist
```

Maps to `AppDeepLink.Downloads`.

### Path-only (tests / internal)

Strings without `://` are treated as path + query only (no host check):

```
/contents/{uuid}/slug
/profile
/packages?code=SUMMER20
```

---

## KMP layer (`AppDeepLink`)

```kotlin
sealed class AppDeepLink {
    data object OpenApp
    data object Profile
    data class Packages(
        val discountCode: String? = null,
        val purchaseReferenceId: String? = null,
    )
    data class CinemaOnline(
        val contentId: String,
        val purchaseReferenceId: String?,
    )
    data object Downloads
    data class ContentDetail(
        val contentId: String,
        val purchaseReferenceId: String? = null,
    )
    data class CategoryDetail(
        val categoryId: String,
    )
    data class PersonDetail(
        val personId: String,
    )
    data object ContinueWatching : AppDeepLink()
    data class ApiListing(
        val relativePath: String,
    )
    data class ArtistsListing(
        val relativePath: String,
    )
}
```

**Entry point:** `AppDeepLinkParser.parse(rawUrl: String): AppDeepLink`

Unit tests: `core/models/src/commonTest/.../AppDeepLinkParserTest.kt`

---

## Parser rules and edge cases

### Host and scheme

- Only `filmnet.ir` (and `www.filmnet.ir`) are accepted for authority-based URLs.
- Any other host → `OpenApp` (safe default, not an error).
- Empty or whitespace URL → `OpenApp`.

### Content IDs

- Second path segment under `contents` must match a **UUID** (`8-4-4-4-12` hex).
- Invalid UUID → `OpenApp`.

### Purchase references

Purchase reference IDs (IPG return) are read from the **third** path segment only when the scheme is one of:

`android`, `ios`, `app`

| URL | `purchaseReferenceId` |
|-----|------------------------|
| `android://filmnet.ir/packages/ref-9` | `ref-9` |
| `https://filmnet.ir/packages/ref-9` | `null` (not treated as IPG) |
| `https://filmnet.ir/contents/{uuid}/my-slug` | `null` (slug is not a ref) |
| `android://filmnet.ir/contents/{uuid}/ref-9` | `ref-9` |

Sanitization (`sanitizePurchaseReference`):

- Percent-decoded
- Blank or literal `"null"` (any case) → `null`

### Query parameters

- Packages coupon: query key `code` (case-insensitive key matching uses lowercase keys).
- First value wins per key.
- Values are percent-decoded (`%20` → space, `+` → space).

### Fragments and tracking

- Fragment (`#…`) and extra query params (`utm=…`) do not affect routing.

### Offline list

- Scheme must be exactly `filmnet`.
- Authority (host) must be `offlinevideolist` (no path).

---

## Payment return (IPG) flow

Deep links are only half of checkout: the backend redirects the user back to a **custom-scheme URL** after payment. The app then **polls** purchase status using the reference id.

```mermaid
sequenceDiagram
  participant App
  participant API
  participant IPG
  App->>API: Start checkout (returnUrl = android/ios://filmnet.ir/…)
  API->>IPG: Redirect user
  IPG->>App: Custom scheme URL with reference in path
  App->>App: AppDeepLinkParser → purchaseReferenceId
  App->>App: Navigate to Packages / Content / Cinema
  App->>App: onResume → onCheckoutForeground(referenceId)
  App->>API: Validate purchase
```

### Return URLs (configured in commerce module)

| Platform | Packages grouped API | Content purchase return | Cinema ticket return |
|----------|----------------------|-------------------------|----------------------|
| Android | `android://filmnet.ir/packages` | `android://filmnet.ir/contents/{videoId}` | `android://filmnet.ir/cinemaOnline/{contentId}` |
| iOS | `ios://filmnet.ir/packages` | `ios://filmnet.ir/contents/{videoId}` | `ios://filmnet.ir/cinemaOnline/{contentId}` |

Fail / non-IPG URLs use `…/packages` or `…/home` as in `AndroidPackagesCheckoutUrlProvider` / `IosPackagesCheckoutUrlProvider`.

After return:

- **Packages screen:** `PackagesCheckoutEffects` calls `PackagesViewModel.onCheckoutForeground(referenceId)` on `ON_RESUME`.
- **Content detail:** `VideoContentPurchaseReturnEffects` does the same when `purchaseReferenceId` is on the route.
- **Cinema:** `CinemaOnlineTicketViewModel.onCheckoutForeground(referenceIdFromUrl)`.

Shared helper: `PurchaseReturnReference.resolve(urlReference, pendingReference)` deduplicates blank/`null` values.

Deduplication: ViewModels keep `lastCheckedReferenceId` so repeated resumes do not spam the API.

---

## Android

### Manifest (`apps/androidMobileApp/src/androidMain/AndroidManifest.xml`)

`MainActivity` declares many `VIEW` intent filters:

- **App Links** (`android:autoVerify="true"`): `https` + `filmnet.ir` / `www.filmnet.ir` for `/`, `/home`, `/contents`, `/packages`, `/profile`, `/cinemaOnline`.
- **HTTP** (no autoVerify): same paths for `http` (legacy).
- **Custom schemes:** `android`, `ios`, `app` → host `filmnet.ir`; `filmnet` → host `offlinevideolist`.

### Activity

`MainActivity`:

- `onCreate` / `onNewIntent`: only handles `Intent.ACTION_VIEW` with non-null `intent.data`.
- `onNewIntent` calls `setIntent(intent)` so the latest link is visible.
- Forwards `uri.toString()` to `FilmnetDeepLinkCoordinator.handleUrl`.

### Coordinator → navigation

`FilmnetDeepLinkCoordinator` maps:

| `AppDeepLink` | Pending action |
|---------------|----------------|
| `OpenApp` | `FocusHomeTab` |
| `Profile` | `OpenProfileHub` (only if `AuthState.ProfileSelected`) |
| `Downloads` | `NavigateOnHome(Downloads)` |
| `ContentDetail` | `NavigateOnHome(VideoContent(id, purchaseReferenceId))` |
| `CategoryDetail` | `NavigateOnHome(Category(id))` |
| `PersonDetail` | `NavigateOnHome(Person(id))` |
| `ContinueWatching` | `NavigateOnHome(ContinueWatching)` |
| `ApiListing` | `NavigateOnHome(ApiListing(relativePath))` |
| `ArtistsListing` | `NavigateOnHome(ArtistsListing(relativePath))` |
| `CinemaOnline` | `NavigateOnHome(CinemaOnlineTicket(...))` |
| `Packages` | `NavigateOnHome(Packages(discountCode, purchaseReferenceId))` |

Consumed in `FilmnetSessionDeepLinkEffects` after `FilmnetDeepLinkCoordinator.isShellReady = true` in `FilmnetSessionLayer`.

### Routes

`FilmnetRoute` encodes `purchaseReferenceId` as query `purchaseRef` on video, packages, and cinema routes (`FilmnetRoute.kt`, `FilmnetNavGraph.kt`).

---

## iOS

### Universal Links

`Filmnet.entitlements`:

```xml
applinks:filmnet.ir
applinks:www.filmnet.ir
```

`iOSApp.swift`:

- `.onOpenURL` → `DeepLinkCoordinator.shared.handleOpenURL`
- `.onContinueUserActivity(NSUserActivityTypeBrowsingWeb)` → same for Universal Links

### URL schemes (`Info.plist`)

| Bundle URL name | Schemes |
|-----------------|---------|
| `ir.filmnet.checkout` | `ios`, `app` |
| `ir.filmnet.offline` | `filmnet` |

HTTPS links do not require a custom scheme; they use Associated Domains + AASA on the server.

### Coordinator → navigation

`DeepLinkCoordinator.PendingRoute` mirrors Android. `HomeView` observes `pendingRoute` and appends `NavigationDestination` cases, then clears pending.

Shell ready: `ContentView` sets `deepLinkCoordinator.isShellReady = true` when auth/splash allows main UI (same deferral pattern as Android).

### Routes

`FilmnetNavigation.swift` / tab stacks pass `purchaseReferenceId` into `PackagesView`, `VideoContentDetailView`, and `CinemaOnlineTicketView`.

---

## Server configuration

Templates live in this repo; **production must serve them on `https://filmnet.ir/.well-known/`** (no redirects, correct `Content-Type`).

### iOS — `apple-app-site-association`

File: [`docs/deeplinking/.well-known/apple-app-site-association`](./.well-known/apple-app-site-association)

Before publish:

1. Replace `APPLE_TEAM_ID` with your Apple Team ID.
2. Confirm bundle id: `ir.filmnet.Filmnet` (or your actual id).
3. Ensure listed `paths` cover all Universal Link routes you need.

Serve at:

- `https://filmnet.ir/.well-known/apple-app-site-association`
- Optionally same on `www.filmnet.ir` if you use that host in entitlements.

### Android — Digital Asset Links

File: [`docs/deeplinking/.well-known/assetlinks.json`](./.well-known/assetlinks.json)

Before publish:

1. Confirm `sha256_cert_fingerprints` match the **upload** and **Play App Signing** certificates for `ir.filmnet`.
   - Upload key (`68:90:BE:…`): extracted from Filmnet Old Google Play release AAB (`Filmnet Old/indra/app/filmnetGooglePlayMasterIdentifierMaster/release/*.aab`, cert `CN=Farid Forootan Shad, O=Robin`).
   - Play App Signing key (`0B:83:83:…`): same Google Play app-signing cert already listed on live `https://filmnet.ir/.well-known/assetlinks.json` for legacy packages.
2. Confirm `package_name` matches the published app (`ir.filmnet` in template).
3. **Append** the `ir.filmnet` block to the live file — do not remove or edit legacy `ir.filmnet.android` entries.

Serve at:

- `https://filmnet.ir/.well-known/assetlinks.json`

Verify:

```bash
# Android Studio: Tools → App Links Assistant
# Or adb:
adb shell pm get-app-links ir.filmnet
```

---

## Sharing content URLs

Use `WebContentShareUrl.build(contentId, slug)` to generate links that match the website and parse back to `ContentDetail`:

```kotlin
WebContentShareUrl.build(
    contentId = "a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11",
    slug = "my-movie-title",
)
// → https://filmnet.ir/contents/a0eebc99-9c0b-4ef8-bb6d-6bb9bd380a11/my-movie-title
```

Slashes in the slug are stripped; empty slug becomes `_`.

---

## Testing

### Unit tests (KMP)

```bash
./gradlew :core:models:testDebugUnitTest \
  --tests "ir.filmnet.navigation.deeplink.AppDeepLinkParserTest"
```

Covers HTTPS/www, custom schemes, coupons, purchase refs, offline list, bad host/UUID, encoding, and share URL round-trip.

### Android instrumented

`FilmnetDeepLinkInstrumentedTest` — launches activity with a home URL and asserts shell visibility.

```bash
./gradlew :apps:androidMobileApp:connectedProductionDebugAndroidTest \
  --tests "ir.filmnet.FilmnetDeepLinkInstrumentedTest"
```

### Manual QA checklist

| Scenario | How to trigger | Expected |
|----------|----------------|----------|
| Content Universal Link | Tap `https://filmnet.ir/contents/{uuid}/…` from Notes/Messages | Detail opens after splash |
| Coupon link | `https://filmnet.ir/packages?code=X` | Packages + coupon applied |
| IPG packages return | Complete test payment | `android/ios://filmnet.ir/packages/{ref}` → success UI |
| IPG content return | Buy on detail | `…/contents/{uuid}/{ref}` → polling on detail |
| Profile | `https://filmnet.ir/profile` | Profile hub when logged in |
| Offline legacy | `filmnet://offlinevideolist` | Downloads screen |
| Cold start | Kill app, open link | Deferred until shell ready, then same destination |
| Home reset | `https://filmnet.ir/home` | Home tab, stack cleared |

### adb examples (Android)

```bash
adb shell am start -a android.intent.action.VIEW \
  -d "https://filmnet.ir/contents/YOUR-UUID-HERE/slug" \
  ir.filmnet

adb shell am start -a android.intent.action.VIEW \
  -d "android://filmnet.ir/packages/test-ref-1" \
  ir.filmnet
```

---

## Adding a new deep link

1. **Extend the model** — Add a variant to `AppDeepLink` in `core/models/.../AppDeepLink.kt`.
2. **Parse** — Update `AppDeepLinkParser.dispatch` (and `extractUriParts` if new host/scheme rules).
3. **Tests** — Add cases to `AppDeepLinkParserTest.kt`.
4. **Android** — Map in `FilmnetDeepLinkCoordinator.apply`; add `FilmnetRoute` + `NavHost` destination if needed; register intent filters in `AndroidManifest.xml` (and AASA/assetlinks paths).
5. **iOS** — Map in `DeepLinkCoordinator.apply`; add `NavigationDestination` + `HomeView` handling; update entitlements/AASA paths if HTTPS.
6. **Server** — Publish updated `.well-known` files when using Universal Links.
7. **Document** — Update the [Supported URLs](#supported-urls) table in this file.

Keep parsing in KMP only; do not duplicate URL logic in Swift or Compose.

---

## Troubleshooting

| Symptom | Likely cause | What to check |
|---------|--------------|---------------|
| Link opens browser, not app | AASA / assetlinks missing or wrong | Server files, Team ID, SHA-256, no redirect on `/.well-known/` |
| App opens but stays on home | Parser returned `OpenApp` | UUID format, host not `filmnet.ir`, log `AppDeepLinkParser.parse(url)` |
| Coupon not applied | Query key not `code` | URL encoding; Packages screen prefilled path |
| IPG return does nothing | Wrong scheme or missing ref | Must be `android`/`ios`/`app`; ref in **third** segment for contents/cinema |
| Purchase success not detected | Resume polling not running | `purchaseReferenceId` on route; `onCheckoutForeground` |
| Profile link ignored | Not logged in / no profile | `AuthState.ProfileSelected` required on both platforms |
| iOS works, Android not (or vice versa) | Platform manifest/entitlements only | Intent filters vs Associated Domains |
| Slug treated as purchase ref | Using custom scheme for marketing URL | Use HTTPS for web slugs; refs only on checkout schemes |

**Debug tip:** Set a breakpoint in `AppDeepLinkParser.parse` and `FilmnetDeepLinkCoordinator.apply` / `DeepLinkCoordinator.apply` to see the resolved `AppDeepLink` before UI mapping.

---

## Source file index

| File | Role |
|------|------|
| `core/models/.../deeplink/AppDeepLink.kt` | Sealed targets |
| `core/models/.../deeplink/AppDeepLinkParser.kt` | Parser |
| `core/models/.../deeplink/AppDeepLinkUri.kt` | Decoding |
| `core/models/.../deeplink/WebContentShareUrl.kt` | Share URL builder |
| `core/models/.../deeplink/AppDeepLinkParserTest.kt` | Unit tests |
| `features/commerce/.../PurchaseReturnReference.kt` | Ref sanitization |
| `features/commerce/.../AndroidPackagesCheckoutUrlProvider.kt` | Android return URLs |
| `features/commerce/.../IosPackagesCheckoutUrlProvider.kt` | iOS return URLs |
| `apps/androidMobileApp/.../MainActivity.kt` | Android ingress |
| `apps/androidMobileApp/.../FilmnetDeepLinkCoordinator.kt` | Android bridge |
| `apps/androidMobileApp/.../FilmnetSessionDeepLinkEffects.kt` | Android consume |
| `apps/androidMobileApp/.../AndroidManifest.xml` | Intent filters |
| `apps/iosApp/.../DeepLinkCoordinator.swift` | iOS bridge |
| `apps/iosApp/.../iOSApp.swift` | iOS ingress |
| `apps/iosApp/.../HomeView.swift` | iOS consume |
| `apps/iosApp/.../Filmnet.entitlements` | Associated domains |
| `docs/deeplinking/.well-known/*` | Server templates |
