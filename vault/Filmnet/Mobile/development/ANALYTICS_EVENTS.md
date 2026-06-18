---
tags:
  - filmnet
  - mobile
aliases:
  - "ANALYTICS EVENTS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: development
source_repo: filmnet-kmp
source_path: docs/development/ANALYTICS_EVENTS.md
source_sha: 0d013deee1373717ab93a79aab20586bffd6ecf6061d2607d65123f2e31efd25
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Analytics Events (Legacy Android)

Reference for how analytics were implemented in **Filmnet Old** (`/Users/benji/Desktop/Develop/Filmnet Old/indra`). Use this when porting event parity to Filmnet-KMP (`:core:analytics`).

---

## Framework overview

The old app does **not** use a custom event bus. Product analytics use a **typed domain model** (`EventInfoModel`) dispatched through a single entry point that fans out to **two backends in parallel**.

```mermaid
flowchart LR
    VM[ViewModel] --> LU[LogUtils.event]
    LU --> FB[FirebaseUtils.logEvent]
    LU --> AT[AdTraceAnalytics.logEvent]
    FB --> FA[Firebase Analytics]
    AT --> AD[AdTrace SDK]
```

| System | SDK | Purpose |
| --- | --- | --- |
| **Firebase Analytics** | `firebase-analytics-ktx` | Product analytics — clicks, auth, scroll, purchases, live channel |
| **AdTrace** | `io.adtrace:android-sdk:2.6.1` | Attribution / MMP — install, login, purchase, uninstall, main-slider click |
| **Sentry** | — | Error logging via `LogUtils.*` with `logOnServer = true` — **not** product analytics |

**Initialization** (`BaseApplication.kt`):

- Firebase: `Firebase.analytics` + user properties set at startup
- AdTrace: `AdTraceHelper.getInstance(context, AdTraceConfig.APP_TOKEN)` — token `no33vxv1gxen`, environment **SANDBOX**

**TV module caveat:** `indra/tv/.../LogUtils.event()` is a **no-op** — ViewModels construct events but nothing is sent.

---

## Entry point

```kotlin
// ir/magicmirror/filmnet/utils/LogUtils.kt
fun event(eventInfoModel: EventInfoModel?) {
    eventInfoModel?.let { info ->
        FirebaseUtils.logEvent(info = info)
        AdTraceAnalytics.logEvent(info = info)
    }
}
```

Events are fired from **ViewModels**, not UI layers directly.

---

## Typed event model

All product events are subclasses of `EventInfoModel` (`indra/core/.../data/local/EventInfoModel.kt`):

| Class | When fired |
| --- | --- |
| `Install` | First app launch (`AccountUtils.isFirstTime`) |
| `SignUp` | New user completes OTP registration |
| `SignIn` | Existing user signs in (OTP or password; TV also supports QR) |
| `Click` | Home/detail row tap (pre-attached to `AppListRowModel`) |
| `ChannelClick` | Live TV channel playback starts |
| `ScrollPercentage` | Home scroll depth when app goes to background |
| `Purchase` | Subscription package or cinema ticket purchase completes |
| `FailedPurchase` | Defined but **never fired** — `logFailedPurchase` is empty |

### Click subtypes (`ClickedItem`)

| Subtype | Firebase event |
| --- | --- |
| `MainSliderItem` | `mainSliderClick` |
| `WideSlider` | `wideSliderClick` |
| `Poster` | `posterClick` |
| `VitrineItem` | `vitrineItemClick` |
| `ExclusiveItem` | `exclusiveItemClick` |
| `NotImportant` | Ignored — no event sent |

Click events are **pre-built** on row models in `AppListRowModel.kt` and fired from `BaseMainViewModel.onListRowSelected()`.

---

## Firebase event catalog

Event names defined in `AppBaseFirebaseUtils.kt` (camelCase strings):

| Event name | Trigger |
| --- | --- |
| `signIn` | Successful login |
| `signUp` | Successful registration |
| `scroll` | Home scroll on background |
| `channelClick` | Live channel play |
| `mainSliderClick` | Main slider item tap |
| `wideSliderClick` | Wide slider item tap |
| `posterClick` | Poster row tap |
| `vitrineItemClick` | Vitrine item tap |
| `exclusiveItemClick` | Exclusive item tap |
| `purchaseMonthlyPackage` | Monthly subscription purchase |
| `purchaseMonthlyPackageRevenue` | Monthly subscription revenue |
| `purchaseTrimesterPackage` | Trimester subscription purchase |
| `purchaseTrimesterPackageRevenue` | Trimester subscription revenue |
| `purchaseSemiAnnualPackage` | Semi-annual subscription purchase |
| `purchaseSemiAnnualPackageRevenue` | Semi-annual subscription revenue |
| `purchaseAnnualPackage` | Annual subscription purchase |
| `purchaseAnnualPackageRevenue` | Annual subscription revenue |
| `purchaseCinemaOnlineTicket` | Cinema online ticket purchase |
| `purchaseCinemaOnlineTicketRevenue` | Cinema ticket revenue |
| `purchasePackage` | Any subscription purchase (aggregate) |
| `purchasePackageRevenue` | Any subscription revenue (aggregate) |

### Firebase parameters

Keys from `CoreAnalyticsUtils.Keys`:

| Key | Used by |
| --- | --- |
| `referrer` | `scroll` |
| `scroll_percentage` | `scroll` (bucketed: 25, 50, 75, 100) |
| `login_approach` | `signIn` — `"password"`, `"otp"`, `"qr-code"` |
| `has_password` | `signIn` |
| `number_of_attempts` | `signIn` |
| `id` | Clicks, purchases |
| `title` | Clicks, purchases |
| `price` | Purchases |
| `discount` | Purchases |
| `effectivePrice` | Purchases |
| `paidPrice` | Purchases (optional) |
| `channel_id` | `channelClick` |
| `channel_name` | `channelClick` |

Revenue events also use Firebase standard params: `amount`, `value`, `currency` = `"IRR"`.

All param values are flattened to strings before send.

### Firebase user properties (set once at init)

`store_name`, `client_identifier`, `version_name`, `version_code`

---

## AdTrace event catalog

Opaque event tokens from `AnalyticsContract.kt`:

| Token | Constant | Trigger |
| --- | --- | --- |
| `73w36u` | `APP_INSTALL` | First launch |
| `vyl4el` | `APP_SIGN_UP` | Registration |
| `az7amx` | `APP_LOGIN` | Login |
| `c01qxk` | `MAIN_SLIDER_CLICK` | Main slider tap only |
| `14xqej` | `APP_PURCHASE` | Subscription purchase |
| `5w1ub2` | `APP_TICKET` | Cinema ticket purchase |
| `7p0m6b` | `APP_UNINSTALL` | App uninstall |

### AdTrace parameters

| Key | Used by |
| --- | --- |
| `app_store_name` | Install, uninstall |
| `value` | Purchase/ticket amount |
| `plan_type` | Subscription purchases (e.g. `MonthlyPackage`) |

Blank param values are stripped before send. AdTrace gets **minimal** params compared to Firebase.

### Firebase vs AdTrace coverage

| Event type | Firebase | AdTrace |
| --- | --- | --- |
| Install | No | Yes (`app_store_name`) |
| SignIn / SignUp | Yes (rich params) | Yes (token only) |
| Clicks (all types) | Yes (`id`, `title`) | Main slider only |
| Scroll | Yes | No |
| ChannelClick | Yes | No |
| Purchase | Yes (detailed + revenue) | Yes (`value`, `plan_type`) |
| FailedPurchase | Stub only | No |

---

## Where events are fired

| ViewModel | Events |
| --- | --- |
| `BaseMainViewModel` | Install, home row clicks, reference-id purchase confirmation |
| `SignInFlowViewModel` | SignIn, SignUp |
| `HomeViewModel` | ScrollPercentage on app background |
| `PackagesListViewModel` | Subscription Purchase |
| `CinemaOnlineTicketViewModel` | Cinema Purchase |
| `PlayerViewModel` | ChannelClick (live HLS URL fetched successfully) |
| `VideoDetailViewModel` | Row clicks |
| `SingleVideoContentViewModel` | Row clicks |

| Other | Events |
| --- | --- |
| `AppUninstallReceiver` | AdTrace `APP_UNINSTALL` |
| `MessagingService.onNewToken` | AdTrace push token only — **no analytics event** |
| `BaseMainActivity` (FCM token) | AdTrace push token; `FirebaseUtils.sendAnalyticsToken()` is **stubbed/empty** |

---

## Not tracked (despite partial infrastructure)

- Notification received / opened / tapped
- Screen views / generic navigation
- VOD playback (start, pause, watch time, completion)
- Search, profile, settings, downloads
- Failed purchase flow
- IMA ad events (comment-only reference in player lib)

---

## Purchase event detail

Purchase models carry `purchaseEventInfoModel` from selection through checkout.

On completion, Firebase fires **four** events for subscriptions:

1. Plan-specific event (e.g. `purchaseMonthlyPackage`) with full price params
2. Plan-specific revenue event
3. Aggregate `purchasePackage`
4. Aggregate `purchasePackageRevenue`

AdTrace fires one event: `APP_PURCHASE` or `APP_TICKET` with `value` (+ `plan_type` for subscriptions).

Purchase types: `MonthlyPackage`, `TrimesterPackage`, `SemiAnnualPackage`, `AnnualPackage`, `CinemaOnlinePackage`.

---

## Key legacy files

| Path | Role |
| --- | --- |
| `indra/app/.../utils/LogUtils.kt` | Mobile analytics entry point |
| `indra/tv/.../utils/LogUtils.kt` | TV no-op stub |
| `indra/core/.../data/local/EventInfoModel.kt` | Typed event model |
| `indra/core/.../data/local/ClickedItem.kt` | Click source taxonomy |
| `indra/core/.../data/local/AppListRowModel.kt` | Pre-attached click events on rows |
| `indra/core/.../data/local/PurchaseModel.kt` | Purchase event on checkout models |
| `indra/core/.../utils/CoreAnalyticsUtils.kt` | Firebase mapper + param keys |
| `indra/app/.../utils/BaseFirebaseUtils.kt` | Firebase `logEvent` implementation |
| `indra/app/src/filmnet/.../AppBaseFirebaseUtils.kt` | Firebase event name constants |
| `indra/app/.../utils/AdTraceAnalytics.kt` | AdTrace mapping from `EventInfoModel` |
| `indra/app/.../utils/AdTraceConfig.kt` | AdTrace app token |
| `indra/libraries/analytics/.../AnalyticsContract.kt` | AdTrace tokens + param keys |
| `indra/libraries/analytics/.../AdTraceEventTracker.kt` | AdTrace SDK wrapper |
| `indra/libraries/analytics/.../AdTraceHelper.kt` | AdTrace init, lifecycle, push token |
| `indra/app/.../BaseApplication.kt` | Firebase + AdTrace initialization |
| `indra/app/.../receiver/AppUninstallReceiver.kt` | Uninstall tracking |

---

## KMP parity notes

Filmnet-KMP has `:core:analytics` with `AnalyticsManager` / `AnalyticsProvider` (Firebase on Android and Apple).

**AdTrace (FS-2251):** `AdTraceAttributionService` in `:core:analytics` with Android SDK (`io.adtrace:android-sdk:2.6.1`) and native iOS shell (`Adtrace-sdk` pod). Push tokens: Android FCM via `setPushToken`, iOS APNs via `setDeviceToken`. Event tokens live in `AdTraceContract`.

When porting Firebase product events (FS-2256):

1. Preserve the **typed event model** pattern — avoid free-form string events scattered in UI
2. Route attribution events through `AdTraceAttributionService.trackEvent` alongside Firebase
3. Keep events in **ViewModels** (MVVM rule)
4. Expect gaps: VOD playback and notification-open events were never tracked in the old app
5. Purchase events are the richest — prioritize parity for checkout flows
