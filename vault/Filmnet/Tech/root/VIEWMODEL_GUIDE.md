---
tags:
  - filmnet
  - tech
aliases:
  - "VIEWMODEL GUIDE"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/VIEWMODEL_GUIDE.md
source_sha: 24edb1ad15c31f1d3bc1d7be38cad4c7e83a62effe38700d71ad97c5935a4876
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# ViewModel Guide (quick reference)

**Canonical spec:** [VIEWMODEL_ARCHITECTURE.md](VIEWMODEL_ARCHITECTURE.md) — read that first for rules, scoping, and step-by-step setup.

Filmnet uses **Pattern A**: shared screen ViewModels are `androidx.lifecycle.ViewModel` classes in `commonMain`, created via `ViewModelProvider.Factory`, scoped with `ViewModelStore` on Android and iOS. Koin provides use cases and repos only.

---

## Mental model

```
┌─────────────────────────────────────────────────────────┐
│  FooViewModel : ViewModel()          (commonMain)       │
│  createFooViewModelFactory()         (commonMain)       │
│  Koin: use cases / repos only        (no VM in Koin)    │
└───────────────────────────┬─────────────────────────────┘
                            │
           ┌────────────────┴────────────────┐
           ▼                                 ▼
  rememberFooViewModel()              FooViewModelWrapper
  (*ViewModelBindings.kt)            (IosViewModelStoreOwner)
  androidMobileApp                    iosApp
```

There is **no** separate “Android wrapper class” that delegates to a plain Kotlin VM. The shared class **is** the ViewModel.

---

## Android (Compose)

**Tab / activity scope** — default owner is the activity:

```kotlin
// FilmnetMainTabShell.kt
val homeViewModel = rememberHomeViewModel()
```

**Nav destination scope** — pass `NavBackStackEntry`:

```kotlin
// ProfileNavGraph.kt
composable(...) { entry ->
    BookmarksScreen(viewModelStoreOwner = entry, ...)
}

// Screen
val vm = rememberBookmarksViewModel(viewModelStoreOwner = viewModelStoreOwner)
LaunchedEffect(vm) { vm.load() }
val state by vm.state.collectAsStateWithLifecycle()
```

**Shared instance across surfaces** — stable key:

```kotlin
// ContinueWatchingViewModelBindings.kt
viewModel(..., key = CONTINUE_WATCHING_VIEW_MODEL_KEY, ...)
```

Do **not** call `vm.onCleared()` from `DisposableEffect`. The store handles lifecycle.

---

## iOS (SwiftUI)

Wrappers resolve the VM from a store and collect `StateFlow`:

```swift
@StateObject private var viewModel = HomeViewModelWrapper()

// Inside wrapper:
let factory = try! DIHelper.shared.getHomeViewModelFactory()
let vm = storeOwner.viewModel(
    key: HomeViewModelFactoryKt.HOME_VIEW_MODEL_KEY,
    factory: factory,
    extras: nil
) as! HomeViewModel
```

- **Per-screen:** `IosViewModelStoreOwner()` in the wrapper (default).
- **Auth (app-wide):** `AuthViewModelWrapper.shared` uses a static store owner; see architecture doc.

After Kotlin changes: `./apps/iosApp/build-framework.sh`.

---

## Adding a new screen VM (checklist)

1. `class XViewModel(...) : ViewModel()` with `viewModelScope` — no manual `CoroutineScope`, no public `onCleared()`.
2. `createXViewModelFactory(...)` + key constant (include route id in key if parameterized).
3. Remove `factory { XViewModel }` from the feature Koin module.
4. `api(libs.androidx.lifecycle.viewmodel)` in feature `build.gradle.kts` (`commonMain`).
5. Android: `rememberXViewModel()` in `*ViewModelBindings.kt`.
6. iOS: update wrapper + `DIHelperExtensions.ios.kt` with `getXViewModelFactory()`.
7. UI triggers `load()` / `refresh()` via `LaunchedEffect` / `.onAppear` (avoid new `init { load() }` unless matching an existing detail screen).
8. `commonTest`: fakes + `Dispatchers.setMain(UnconfinedTestDispatcher())` — see below.

---

## Testing (`commonTest`)

Examples:

| Module | Test file |
|--------|-----------|
| User activity | `features/user-activity/.../WatchHistoryViewModelTest.kt` |
| Search | `features/search/.../SearchViewModelTest.kt` |
| Category | `features/category/.../CategoryViewModelTest.kt` |
| Commerce profile | `features/commerce/.../CommerceProfileViewModelTest.kt` |

Pattern:

```kotlin
@BeforeTest fun setUp() { Dispatchers.setMain(UnconfinedTestDispatcher()) }
@AfterTest fun tearDown() { Dispatchers.resetMain() }

@Test
fun load_success() = runTest {
    val vm = MyViewModel(FakeUseCase())
    vm.load()
    advanceUntilIdle()
    assertFalse(vm.state.value.isLoading)
}
```

Construct the ViewModel directly in tests; factories are for UI integration only.

---

## Where things live

| What | Where |
|------|--------|
| ViewModel + factory | `features/<feature>/src/commonMain/kotlin/.../viewmodel/` |
| Android bindings | `apps/androidMobileApp/.../ui/**/**ViewModelBindings.kt` |
| iOS store helper | `apps/iosApp/iosApp/Common/IosViewModelStoreOwner.swift` |
| iOS DI factories | `core/shared/src/iosMain/.../DIHelperExtensions.ios.kt` |
| iOS resolver | `core/shared/src/iosMain/.../ViewModelStoreResolver.ios.kt` |

---

## Common mistakes

| Don't | Do instead |
|-------|------------|
| `factory { HomeViewModel(...) }` in Koin | `createHomeViewModelFactory()` + `rememberHomeViewModel()` |
| `CoroutineScope(SupervisorJob() + Main)` in VM | `viewModelScope` |
| `DisposableEffect { vm.onCleared() }` | Rely on `ViewModelStore` |
| `koinInject<HomeViewModel>()` in Compose | `rememberHomeViewModel()` |
| `getHomeViewModel()` from Koin on iOS | `getHomeViewModelFactory()` + store |
| `viewmodel-compose` in features with tvOS | `api(libs.androidx.lifecycle.viewmodel)` only |

---

## Legacy / out of scope

- **`docs/examples/AndroidViewModelWrapper_EXAMPLE.kt`** — pre–Pattern A delegate wrapper; **do not copy** for new screens. Use `*ViewModelBindings.kt` under `androidMobileApp` instead.
- **`StartupConfigViewModel`** — Android-only; not part of shared Pattern A.

---

## Further reading

- [VIEWMODEL_ARCHITECTURE.md](VIEWMODEL_ARCHITECTURE.md) — full rules and migration status
- [CLEAN_ARCHITECTURE_STANDARDS.md](CLEAN_ARCHITECTURE_STANDARDS.md) — layer boundaries
- [DEVELOPMENT_GUIDELINES.md](../../DEVELOPMENT_GUIDELINES.md) — Hub
- [development/AI_AGENTS.md](../development/AI_AGENTS.md) — Agent rules for ViewModels
