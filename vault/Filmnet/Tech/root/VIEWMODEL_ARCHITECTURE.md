---
tags:
  - filmnet
  - tech
aliases:
  - "VIEWMODEL ARCHITECTURE"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/VIEWMODEL_ARCHITECTURE.md
source_sha: bb44c2b3ffd2eb25a1611efb46ee3b6ca3016bcba41df2a714626026bbdbba06
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# ViewModel Architecture (Pattern A)

Filmnet-KMP uses **Pattern A**: shared screen ViewModels extend `androidx.lifecycle.ViewModel` in `commonMain`, are created via `ViewModelProvider.Factory`, and are scoped with `ViewModelStore` on Android and iOS. Koin registers **use cases, repositories, and routers only** — not screen ViewModels.

## Stack

| Layer | Responsibility |
|-------|----------------|
| `commonMain` | `class FooViewModel(...) : ViewModel()` — business logic, `viewModelScope`, `StateFlow` |
| `commonMain` | `createFooViewModelFactory(...)` + stable `*_VIEW_MODEL_KEY` (or keyed by route id) |
| Koin module | Use cases, repos, routers — **no** `factory { FooViewModel(...) }` |
| Android (`androidMobileApp`) | `rememberFooViewModel()` in `*ViewModelBindings.kt` |
| iOS (`iosApp`) | `IosViewModelStoreOwner` + `DIHelper.getFooViewModelFactory()` in wrappers |
| `core/shared` (iosMain) | `DIHelperExtensions.ios.kt` — factory helpers for Swift |
| `core/shared` (iosMain) | `ViewModelStoreResolver.ios.kt` — resolves VM from store on iOS |

Gradle: feature modules use `api(libs.androidx.lifecycle.viewmodel)` in `commonMain` (not `viewmodel-compose`, to keep tvOS builds working).

## Rules

1. **No manual `CoroutineScope`** in screen ViewModels — use `viewModelScope`.
2. **No `onCleared()` in shared code** — the framework clears `viewModelScope`; do not expose `fun onCleared()` for UI to call.
3. **No load in `init`** — trigger `load()` / `refresh()` from `LaunchedEffect` (Android) or `.onAppear` (iOS). `HomeViewModel` may still observe auth in `init` (not a data fetch).
4. **Do not register screen ViewModels in Koin** — only factories wired from Compose/Swift via bindings.
5. **Stable keys** when the same VM must be shared across destinations (e.g. `CONTINUE_WATCHING_VIEW_MODEL_KEY` for home widget + full screen).

## Scoping

| Scope | Android | iOS | Example |
|-------|---------|-----|---------|
| Activity / tab shell | `LocalViewModelStoreOwner.current` (activity) | `IosViewModelStoreOwner()` per tab wrapper | `Home`, `Search`, `Categories`, `Auth` |
| Nav back stack entry | Pass `NavBackStackEntry` as `ViewModelStoreOwner` | `IosViewModelStoreOwner()` per screen wrapper | `Bookmarks`, `CategoryDetail`, `VideoContentDetail` |
| Shared activity key | `viewModel(key = "...")` | Same key in `storeOwner.viewModel(key:...)` | `ContinueWatching` (widget + screen) |
| Route-parameterized | Key includes id: `"VideoContentDetail:$contentId"` | Same | Detail screens |

**Auth on iOS:** `AuthViewModelWrapper.shared` holds a **static** `IosViewModelStoreOwner` so auth state survives like the old Koin `single`. `rebindAfterKoinRestart()` clears that store and re-resolves after DI reset.

## Adding a new screen ViewModel

### 1. Shared ViewModel + factory

```kotlin
// features/myfeature/.../MyScreenViewModel.kt
class MyScreenViewModel(
    private val useCase: MyUseCase,
) : ViewModel() {

    private val _state = MutableStateFlow(MyState())
    val state: StateFlow<MyState> = _state.asStateFlow()

    fun load() {
        viewModelScope.launch { /* ... */ }
    }
}
```

```kotlin
// features/myfeature/.../MyScreenViewModelFactory.kt
const val MY_SCREEN_VIEW_MODEL_KEY = "MyScreen"

fun createMyScreenViewModelFactory(
    useCase: MyUseCase,
): ViewModelProvider.Factory = viewModelFactory {
    initializer {
        MyScreenViewModel(useCase = useCase)
    }
}
```

Remove any `factory { MyScreenViewModel(...) }` from the feature Koin module.

### 2. Android binding

```kotlin
// apps/androidMobileApp/.../MyScreenViewModelBindings.kt
@Composable
internal fun rememberMyScreenViewModel(
    viewModelStoreOwner: ViewModelStoreOwner = checkNotNull(LocalViewModelStoreOwner.current),
    useCase: MyUseCase = koinInject(),
): MyScreenViewModel = viewModel(
    modelClass = MyScreenViewModel::class,
    viewModelStoreOwner = viewModelStoreOwner,
    key = MY_SCREEN_VIEW_MODEL_KEY,
    factory = createMyScreenViewModelFactory(useCase = useCase),
)
```

Use in composable:

```kotlin
val vm = rememberMyScreenViewModel(viewModelStoreOwner = entry) // nav-scoped
LaunchedEffect(vm) { vm.load() }
val state by vm.state.collectAsStateWithLifecycle()
```

Do **not** use `DisposableEffect { onDispose { vm.onCleared() } }`.

### 3. iOS wrapper

```swift
final class MyScreenViewModelWrapper: ObservableObject {
    private let viewModel: MyScreenViewModel
    // ...

    init(storeOwner: IosViewModelStoreOwner = IosViewModelStoreOwner()) {
        let factory = try! Shared.DIHelper.shared.getMyScreenViewModelFactory()
        guard let vm = storeOwner.viewModel(
            key: MyScreenViewModelFactoryKt.MY_SCREEN_VIEW_MODEL_KEY,
            factory: factory,
            extras: nil
        ) as? MyScreenViewModel else { fatalError(...) }
        self.viewModel = vm
    }
}
```

Add `getMyScreenViewModelFactory()` to `core/shared/.../DIHelperExtensions.ios.kt`.

### 4. Tests

Use `Dispatchers.setMain(UnconfinedTestDispatcher())` in `commonTest`; construct the ViewModel directly with fakes (no factory required). Do not call `onCleared()`.

## File locations (reference)

| Area | Bindings / wrappers |
|------|---------------------|
| Tabs | `ui/tabs/HomeViewModelBindings.kt`, `SearchViewModelBindings.kt`, `CategoryViewModelBindings.kt` |
| User activity | `ui/useractivity/ContinueWatchingViewModelBindings.kt`, `WatchHistoryViewModelBindings.kt` |
| Profile / commerce | `ui/profile/BookmarksViewModelBindings.kt`, `CommerceProfileViewModelBindings.kt` |
| Auth | `ui/auth/AuthViewModelBindings.kt` |
| Detail | `ui/categorydetail/`, `ui/artistdetail/`, `ui/videocontentdetail/`, `ui/downloads/`, `ui/packages/` |
| iOS glue | `apps/iosApp/iosApp/Common/IosViewModelStoreOwner.swift` |

## Out of scope (not Pattern A)

- **`StartupConfigViewModel`** — Android-only overlay helper with a local scope; not a shared KMP screen VM.
- **`PlaybackReporter`** — Koin `factory`, not a UI ViewModel; iOS may call `onCleared()` on the reporter instance when the player dismisses.
- **Platform services** (`DownloadManager`, `FlowHelpers`, image loaders) — may use their own scopes; different lifecycle.

## tvOS vs iOS (`core/shared` framework exports)

The **iOS** `Shared` framework exports `org.jetbrains.androidx.lifecycle:lifecycle-viewmodel` and feature modules that define screen ViewModels, so Swift can use `ViewModelProvider.Factory` + `IosViewModelStoreOwner`.

The **tvOS** `Shared` framework intentionally exports a smaller dependency set (network, models, auth, design system, etc.) and does **not** export `lifecycle-viewmodel` or feature ViewModel modules. tvOS screens should keep using tvOS-specific presentation code until those modules are added to the tvOS export list.

## Migration status

All shared **screen** ViewModels used by Android Mobile and iOS apps are on Pattern A (completed 2026). New features should follow this doc only; do not reintroduce Koin `factory`/`single` for ViewModels or manual `onCleared()` from UI.

For narrative background on why `androidx.lifecycle.ViewModel` works in KMP, see JetBrains/AndroidX multiplatform lifecycle artifacts and `core/shared` iOS framework exports.
