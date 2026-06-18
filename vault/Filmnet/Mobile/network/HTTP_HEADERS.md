---
tags:
  - filmnet
  - mobile
aliases:
  - "HTTP HEADERS"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: network
source_repo: filmnet-kmp
source_path: docs/network/HTTP_HEADERS.md
source_sha: 9caca41c8b3f72cc565a303911e9926ff3a3230fdefd7e6090b639433d760cd6
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# HTTP Request Headers Implementation

## Overview

All HTTP requests now automatically include the following headers:
- `Platform` - Android or iOS
- `Store` - App Store or Play Store
- `Client-Identifier` - Application bundle ID
- `Build-Number` - Build number
- `Version-Number` - Version name
- `Device-Id` - Unique device identifier
- `User-Id` - Current user ID (if logged in)
- `Authorization` - Access token (if authenticated)
- `Profile-Id` - Current profile ID (if profile selected)

## Architecture

### Components

1. **HeaderConstants** - Header key constants
2. **HeaderProvider** - Interface for getting header values
3. **HeaderProviderImpl** - Implementation using SessionManager
4. **BuildConfigProvider** - Platform-specific build config values
5. **HttpRequestInterceptor** - Ktor plugin that adds headers to requests

### Setup

To enable automatic headers, create a `HeaderProvider` and pass it to `networkModule`:

```kotlin
// In your app initialization (e.g., DIHelper or Application class)

import ir.filmnet.auth.domain.DeviceInfoProvider
import ir.filmnet.auth.domain.DeviceInfoProviderImpl
import ir.filmnet.network.BuildConfigProvider
import ir.filmnet.network.HeaderProvider
import ir.filmnet.network.HeaderProviderImpl
import ir.filmnet.network.networkModule
import ir.filmnet.session.SessionManager
import org.koin.dsl.module

fun initializeWithHeaders(
    baseUrl: String,
    context: Any?, // Android Context or iOS view controller
    sessionManager: SessionManager
) {
    // Create BuildConfigProvider
    val buildConfigProvider = BuildConfigProvider(context)
    
    // Create DeviceInfoProvider
    val deviceInfoProvider = DeviceInfoProviderImpl(context)
    
    // Create device ID provider function
    val deviceIdProvider = { 
        deviceInfoProvider.getDeviceInfo().unique_identifier 
    }
    
    // Create HeaderProvider
    val headerProvider = HeaderProviderImpl(
        sessionManager = sessionManager,
        buildConfigProvider = buildConfigProvider,
        deviceIdProvider = deviceIdProvider
    )
    
    // Initialize Koin with HeaderProvider
    startKoin {
        modules(
            networkModule(baseUrl, headerProvider), // ← Pass HeaderProvider here
            // ... other modules
        )
    }
}
```

### Android Example

```kotlin
// In Application class
import android.app.Application
import ir.filmnet.auth.domain.DeviceInfoProviderImpl
import ir.filmnet.network.BuildConfigProvider
import ir.filmnet.network.HeaderProviderImpl
import ir.filmnet.network.networkModule
import ir.filmnet.session.SessionManager
import org.koin.android.ext.koin.androidContext
import org.koin.core.context.startKoin

class FilmnetApp : Application() {
    override fun onCreate() {
        super.onCreate()
        
        val sessionManager: SessionManager = // Get from session module
        val buildConfigProvider = BuildConfigProvider(this)
        val deviceInfoProvider = DeviceInfoProviderImpl(this)
        
        val headerProvider = HeaderProviderImpl(
            sessionManager = sessionManager,
            buildConfigProvider = buildConfigProvider,
            deviceIdProvider = { 
                deviceInfoProvider.getDeviceInfo().unique_identifier 
            }
        )
        
        startKoin {
            androidContext(this@FilmnetApp)
            modules(
                networkModule(baseUrl = "https://api.filmnet.com", headerProvider),
                // ... other modules
            )
        }
    }
}
```

### iOS Example

```kotlin
// In KoinInit.kt or similar
import ir.filmnet.auth.domain.DeviceInfoProviderImpl
import ir.filmnet.network.BuildConfigProvider
import ir.filmnet.network.HeaderProviderImpl
import ir.filmnet.network.networkModule
import ir.filmnet.session.SessionManager
import org.koin.core.context.startKoin

fun initializeKoin(context: Any?) {
    val sessionManager: SessionManager = // Get from session module
    val buildConfigProvider = BuildConfigProvider(context)
    val deviceInfoProvider = DeviceInfoProviderImpl(context)
    
    val headerProvider = HeaderProviderImpl(
        sessionManager = sessionManager,
        buildConfigProvider = buildConfigProvider,
        deviceIdProvider = { 
            deviceInfoProvider.getDeviceInfo().unique_identifier 
        }
    )
    
    startKoin {
        modules(
            networkModule(baseUrl = "https://api.filmnet.com", headerProvider),
            // ... other modules
        )
    }
}
```

### Optional Headers

If `HeaderProvider` is not provided (or `null`), headers will not be added automatically. This is useful for:
- Testing without headers
- Public APIs that don't require headers
- Backward compatibility

```kotlin
// Headers will NOT be added
networkModule(baseUrl, headerProvider = null)
```

## Header Values

### Platform Values
- `HeaderConstants.Values.ANDROID` - "Android"
- `HeaderConstants.Values.IOS` - "iOS"

### Header Keys
All header keys are defined in `HeaderConstants.Keys`:
- `PLATFORM`
- `STORE`
- `CLIENT_IDENTIFIER`
- `BUILD_NUMBER`
- `VERSION_NUMBER`
- `DEVICE_ID`
- `USER_ID`
- `AUTHORIZATION`
- `PROFILE_ID`

## Implementation Details

### Authorization Header Priority

The `Authorization` header uses the following priority:
1. Profile token (if profile is selected)
2. User token (if user is logged in)
3. No authorization header (if not authenticated)

### Dynamic Headers

Headers are fetched dynamically on each request:
- User ID and Authorization tokens are retrieved from SessionManager
- Device ID is fetched from DeviceInfoProvider
- Build config values are cached per BuildConfigProvider instance

## Testing

To test without headers:

```kotlin
// In test setup
val testHttpClient = HttpClient(OkHttp) {
    // No HeaderProvider, no headers added
}
```

Or create a mock HeaderProvider:

```kotlin
val mockHeaderProvider = object : HeaderProvider {
    override suspend fun getPlatform() = "Test"
    override suspend fun getStore() = "Test Store"
    // ... other methods
}
```
