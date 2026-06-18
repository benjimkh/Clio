---
tags:
  - filmnet
  - mobile
aliases:
  - "PUSH NOTIFICATIONS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: deeplinking
source_repo: filmnet-kmp
source_path: docs/deeplinking/PUSH_NOTIFICATIONS.md
source_sha: c21f3a47987952d1e5225c500201debd39ec2ab02194aab073fc28683702fb9a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Push Notifications

Firebase push notification payloads, navigation types, and JSON examples.

| Field | Value |
| --- | --- |
| **Type** | Technical Spec |
| **TAG** | Filmnet |
| **Created** | August 7, 2024 2:03 PM |
| **Created By** | Mohammad Hossein Tahmasebi |
| **Last Edited** | August 17, 2024 7:19 PM |
| **Last Edited By** | m milad shabani |

## Overview

The application handles Firebase push notifications to direct users to various sections or functionalities within the app. The notifications can contain different types of navigation configurations that determine the specific actions to be performed when a user interacts with the notification.

## Data Models

### AppNotificationModel

The `AppNotificationModel` represents the structure of the notification payload received from Firebase. It includes the following fields:

- **title**: The title of the notification.
- **message**: The message body of the notification.
- **navigationConfigurationJson**: A JSON string containing the navigation configuration details.
- **expirationDate** (Optional): The expiration date of the notification, after which it should be ignored.
- **navigationConfiguration** (Optional): A parsed object from `navigationConfigurationJson` that defines the navigation action.

```kotlin
data class AppNotificationModel(
    @SerializedName("title") val title: String,
    @SerializedName("message") val message: String,
    @SerializedName("navigation") val navigationConfigurationJson: String?,
    @SerializedName("expiration_date") val expirationDate: Date?
) {
    var navigationConfiguration: NavigationConfigurationModel.WithUrl? = null
}
```

### NavigationConfigurationModel.WithUrl

The `WithUrl` data class represents navigation configurations that include a URL. It contains:

- **apiUrl** (Optional): The API URL for data fetching.
- **url** (Optional): The URL for web navigation.
- **referenceId** (Optional): An ID for specific content or entities.
- **type**: The type of navigation (e.g., genres list, external route).

```kotlin
@Parcelize
data class WithUrl(
    @SerializedName("api_url") val apiUrl: String?,
    @SerializedName("url") val url: String?,
    @SerializedName("reference_id") val referenceId: String?,
    @get: NavigationType @SerializedName("navigation_type") val type: String
) : NavigationConfigurationModel(), Parcelable
```

## Features Supported with Firebase Push Notifications

1. **Displaying Notifications** — Receives and displays notifications with titles, messages, and optional images.
2. **Navigation Based on Notification Data** — Routes users to various sections of the app based on the `navigationConfiguration`.
3. **Customizing Notification Channels** — Supports different notification channels for various types of notifications.
4. **Expiration Handling** — Ignores notifications that are past their expiration date.

## JSON Examples

Below are examples of JSON payloads that the application can handle. Each example demonstrates a different type of navigation.

### Example 1: External Route Navigation

```json
{
  "title": "Special Offer!",
  "message": "Click here to learn more about our special offer.",
  "navigation": {
    "api_url": null,
    "url": "https://filmnet.ir/news",
    "reference_id": null,
    "navigation_type": "external_route"
  },
  "expiration_date": "2024-08-31T23:59:59Z"
}
```

### Example 2: Person Detail Navigation

```json
{
  "title": "Learn more about your favorite artist!",
  "message": "Click here to see more details.",
  "navigation": {
    "api_url": null,
    "url": null,
    "reference_id": "447b4823-1f80-477b-810c-fe20e0d355bd",
    "navigation_type": "person"
  },
  "expiration_date": "2024-10-15T23:59:59Z"
}
```

### Example 3: Get By Filter Navigation

```json
{
  "title": "Filtered Content",
  "message": "Browse content filtered by your preferences.",
  "navigation": {
    "api_url": "https://api-v2.filmnet.ir/video-contents?offset=0&count=24&order=Latest",
    "url": null,
    "reference_id": null,
    "navigation_type": "get_by_filter"
  },
  "expiration_date": "2024-10-31T23:59:59Z"
}
```

### Example 4: Category Navigation

```json
{
  "title": "Category Details",
  "message": "View more details in this category.",
  "navigation": {
    "api_url": null,
    "url": null,
    "reference_id": "263baa3f-aca6-44b3-86f0-297d04fef155",
    "navigation_type": "category"
  },
  "expiration_date": "2024-10-01T23:59:59Z"
}
```

### Example 5: Continue Watching Navigation

```json
{
  "title": "Continue Watching",
  "message": "Resume watching your unfinished videos.",
  "navigation": {
    "api_url": null,
    "url": null,
    "reference_id": null,
    "navigation_type": "continue_watching"
  },
  "expiration_date": "2024-07-31T23:59:59Z"
}
```

### Example 6: Video Content

```json
{
  "title": "Content",
  "message": "Content",
  "navigation": {
    "api_url": "",
    "url": "",
    "reference_id": "B9FC1BE4-6E45-4365-A2F6-BD3141C18436",
    "navigation_type": "content"
  },
  "expiration_date": "2024-09-30T23:59:59Z"
}
```

### Example 7: Internal Route Navigation — Cinema Online

```json
{
  "title": "Watch Now: Cinema Online",
  "message": "Your favorite movies are just a click away. Start streaming now!",
  "navigation": {
    "api_url": null,
    "url": "cinema_online",
    "reference_id": "bb041f14-8dc2-4a89-9afe-0f7c2bc67f7f",
    "navigation_type": "internal_route"
  },
  "expiration_date": "2024-11-30T23:59:59Z"
}
```

### Example 8: Internal Route Navigation — Packages With Discount Code

```json
{
  "title": "Package List",
  "message": "find new discount with this notification",
  "navigation": {
    "api_url": null,
    "url": "packages",
    "reference_id": "tst100-prborwn",
    "navigation_type": "internal_route"
  },
  "expiration_date": "2024-11-30T23:59:59Z"
}
```

> No store version of the application can apply a discount. In other versions, the discount code is ignored, and the package list is shown.

## Handling Navigation Types

The application uses the `onNavigationNeeded` function to handle various navigation types based on the `navigationConfiguration` parsed from the notification payload.

Here is a brief overview of how different navigation types are handled:

1. **GET_BY_FILTER** — Navigates to a filtered list of videos using the provided `apiUrl`.
2. **PERSON** — Navigates to the details of a person using the provided `referenceId`.
3. **CATEGORY** — Handles navigation within a category, potentially involving additional user actions.
4. **CONTENT** — Navigates to the details of a video content using the provided `referenceId`.
5. **EXTERNAL_ROUTE** — Opens an external URL using the provided `url`.
6. **CONTINUE_WATCHING** — Navigates to the "Continue Watching" section.

---

## Legacy Android implementation (Filmnet Old)

Reference codebase: `/Users/benji/Desktop/Develop/Filmnet Old/indra` (phone module: `indra/app`).

### Architecture overview

```mermaid
flowchart TD
    FCM[FCM data message] --> MS[MessagingService.onMessageReceived]
    MS --> Parse[Parse AppNotificationModel + navigation JSON]
    Parse --> Exp{expiration check}
    Exp --> PI[Build PendingIntent by navigation_type]
    PI -->|external_route| Browser[Open browser]
    PI -->|in-app types| MA[MainActivity + navigation extra]
    PI -->|null navigation| Home[MainActivity home only]
    MA --> Cold{Cold or warm start?}
    Cold -->|Cold| Splash[Splash nav arg → onStartedFromNotification]
    Splash --> Deferred[Store notificationNavigationConfig]
    Deferred --> HomeNav[onNavigatedToHomeFragment]
    HomeNav --> Nav[onNavigationNeeded]
    Cold -->|Warm singleInstance| NewIntent[onNewIntent → onNavigationNeeded]
    Nav --> UI[UiActions / NavController]
```

### Entry points

| File | Role |
| --- | --- |
| `indra/app/.../firebase/MessagingService.kt` | Full FCM handler: receive, display, token upload |
| `indra/app/src/main/AndroidManifest.xml` | Service registration, FCM default icon/color/channel meta-data |
| `indra/app/.../viewmodel/UserViewModel.kt` | Topic subscription + token fetch on sign-in |
| `indra/app/.../ui/BaseMainActivity.kt` | `POST_NOTIFICATIONS` permission, FCM token UI actions, warm-tap intent handling |
| `indra/app/.../ui/BaseSplashFragment.kt` | Cold-start navigation via splash nav-graph arg |
| `indra/tv/.../firebase/MessagingService.kt` | TV: token refresh only — **no notification display** |

### Receiving and displaying notifications

`MessagingService.onMessageReceived` handles a message when **either**:

- `remoteMessage.data` is non-empty, **or**
- FCM `notification.title` and `notification.body` are both present

Parsing flow:

1. Serialize `remoteMessage.data` map to JSON → `AppNotificationModel`
2. Parse nested `navigation` JSON string → `NavigationConfigurationModel.WithUrl`
3. Build `NotificationCompat` with `BigTextStyle`; optional `BigPictureStyle` if `notification.imageUrl` is set (Glide sync load)
4. Notification id: `Integer.parseInt(SimpleDateFormat("ddHHmmss").format(Date()))`

**Notification channels** (created per notification on Android O+):

| Channel ID | Display name (FA) | Used when |
| --- | --- | --- |
| `General` | عمومی (`fcm_general_channel`) | No navigation, or `external_route` |
| `Content` | محتوا (`fcm_content_channel`) | All in-app navigation types |

**Known quirk:** Manifest default channel is `@string/fcm_general_channel` (localized label), but runtime channel IDs are `"General"` / `"Content"` — they do not match.

**Expiration handling** (likely bug):

```kotlin
appNotificationModel.expirationDate?.let { if (it.after(Date())) return }
```

If `expiration_date` is **after** now, the notification is **skipped**. Intended behavior is probably the opposite (skip when **before** now). See spec section above.

### Tap intent routing

| `navigation_type` | PendingIntent target |
| --- | --- |
| `external_route` | Browser intent via `IntentUtils.getOpenWebPageInt` |
| `null` | `MainActivity` (home only, no extra) |
| All other types | `MainActivity` + intent extra `navigation` = raw navigation JSON string |

Intent extra key: `DataUtils.Arguments.Keys.NAVIGATION_CONFIGURATION` = `"navigation"`.

### Navigation after tap

**Cold start:** Splash nav-graph arg `navigationConfiguration` → `BaseMainViewModel.onStartedFromNotification()` stores config → deferred until first home load via `onNavigatedToHomeFragment()` → `onNavigationNeeded()`.

**Warm tap** (`MainActivity` is `singleInstance`): `onNewIntent` parses navigation extra, pops to home, calls `onNavigationNeeded()` immediately.

**`onNavigationNeeded` routing** (`BaseMainViewModel`):

| Type | Action |
| --- | --- |
| `content` | `onVideoSelectedById(referenceId)` |
| `person` | `onArtistDetailByIdSelected(referenceId)` |
| `category` | Category detail flow (may involve user action) |
| `tag` | `onTagByIdSelected(referenceId)` |
| `get_by_filter` | `onVideosCarouselMoreSelected(apiUrl)` |
| `external_route` | `onExternalUrlSelected(url)` |
| `live_channel` | `onChannelSelectedById(referenceId)` |
| `continue_watching` | `NavigateToContinueWatch` |
| `internal_route` | URL substring match: `continue-watching`, `cinema_online`, `packages` (+ optional `referenceId` for discount code) |
| List carousels | `categories`, `genres`, `persons`, `tags` — require `apiUrl` |

For `internal_route` + `packages`: store builds ignore discount code in `referenceId`; other builds pass it to the packages screen.

### Token and topic lifecycle

```mermaid
sequenceDiagram
    participant FCM as Firebase
    participant MS as MessagingService
    participant UV as UserViewModel
    participant API as Backend

    FCM->>MS: onNewToken
    MS->>MS: FcmUtils.setTokenSent(false)
    alt user signed in
        MS->>API: POST user-self/notification-token
    end
    MS->>MS: AdTrace setPushToken

    UV->>FCM: subscribeToTopic General + Content
    UV->>API: POST notification-token on sign-in if not sent
```

| Step | Details |
| --- | --- |
| Token API | `POST user-self/notification-token` body `{ "notification_token": "<token>" }` |
| Topics | `General`, `Content` — subscribed from `UserViewModel.init` |
| Logout reset | `FcmUtils.resetFcmUtils()` clears topic + token-sent flags |
| Analytics | AdTrace push token registration only — **no notification open/receive events** |

### Key legacy files

| Path | Description |
| --- | --- |
| `indra/core/.../data/AppNotificationModel.kt` | Push payload model |
| `indra/core/.../data/NavigationConfigurationModel.kt` | Navigation model + `NavigationTypes` |
| `indra/core/.../utils/FcmUtils.kt` | Topic/token SharedPreferences |
| `indra/core/.../utils/DataUtils.kt` | `"navigation"` intent key |
| `indra/app/.../viewmodel/BaseMainViewModel.kt` | `onNavigationNeeded`, deferred notification nav |
| `indra/app/.../firebase/MessagingService.kt` | Core FCM handler |

**Related (not FCM):** Download notifications in `libraries/downloadmanager` use a separate `notificationNavigationDel` extra for tap handling.

---

## Filmnet-KMP implementation (FS-2239 — in progress)

| Layer | Path | Status |
|-------|------|--------|
| Payload parser | `core/models/.../push/PushNotificationParser.kt` | Done — data map + expiration (correct past-date logic) |
| Token API | `core/auth/.../PushNotificationApiImpl.kt` | `POST /users/_self/notification-token` |
| Android FCM service | `apps/androidMobileApp/.../push/FilmnetMessagingService.kt` | Receive, display, token refresh |
| Tap navigation | `FilmnetDeepLinkCoordinator.handlePushNavigation` + `"navigation"` extra | WidgetNavigationMapper bridge |
| iOS FCM + tap navigation | `apps/iosApp/iosApp/Common/Push/` | Receive, token sync, tap → `DeepLinkCoordinator` |
| Firebase config (Android) | `apps/androidMobileApp/google-services.json` | **Required** — register `ir.filmnet` (see `google-services.json.example`) |
| Firebase config (iOS) | `apps/iosApp/GoogleService-Info.plist` | **Required** — register `ir.filmnet.Filmnet` (see `GoogleService-Info.plist.example`) |
| Topics | `General`, `Content` on sign-in | Android + iOS |
| AdTrace push token | `AdTraceAttributionService` + platform SDK | Android FCM + iOS APNs device token |
