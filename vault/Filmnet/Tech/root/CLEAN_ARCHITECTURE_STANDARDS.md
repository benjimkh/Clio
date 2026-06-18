---
tags:
  - filmnet
  - tech
aliases:
  - "CLEAN ARCHITECTURE STANDARDS"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/CLEAN_ARCHITECTURE_STANDARDS.md
source_sha: ccaa5a330be0e64fef4e8220844043fce4f739ee372cf857eb88559f4479c690
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Clean Architecture Standards

## Overview

All Filmnet modules MUST follow the Clean Architecture pattern as demonstrated in the `features/home` module. This ensures consistency, maintainability, and testability across the codebase.

## Core Principles

1. **Dependency Rule**: Dependencies point inward. Domain layer has no dependencies on outer layers.
2. **Separation of Concerns**: Each layer has distinct responsibilities.
3. **Testability**: Each layer can be tested independently.
4. **Framework Independence**: Business logic is independent of frameworks.

## Standard Module Structure

```
module/src/commonMain/kotlin/ir/filmnet/[module]/
├── data/                    # Data Layer (implements domain contracts)
│   ├── config/             # API interfaces and implementations
│   ├── model/              # DTOs, Response models, Mappers
│   └── repository/         # Repository implementations
├── domain/                  # Domain Layer (business logic)
│   ├── *Repository.kt      # Repository interfaces
│   ├── *UseCase.kt         # Use cases (business rules)
│   └── model/              # Domain models (optional, if different from DTOs)
├── presentation/            # Presentation Layer (or 'viewmodel' for features)
│   ├── *ViewModel.kt       # ViewModels
│   ├── *State.kt           # UI State
│   ├── *Event.kt           # UI Events
│   └── *Error.kt           # Presentation errors
├── di/                      # Dependency Injection
│   └── *Module.kt          # Koin modules
└── router/                  # Navigation (for features only)
    └── *Router.kt          # Navigation logic
```

## Layer Responsibilities

### 1. Data Layer (`data/`)

**Purpose**: Implements data sources and repository interfaces defined in domain layer.

**Contains**:
- API interfaces and implementations (`config/`)
- DTOs (Data Transfer Objects) and response models (`model/`)
- Mappers to convert DTOs to domain models (`model/`)
- Repository implementations (`repository/`)

**Rules**:
- Depends on domain layer (implements repository interfaces)
- Handles data fetching, caching, and persistence
- Converts external data to domain models
- Never exposes DTOs to domain or presentation layers

**Example**:
```kotlin
// data/config/HomeApi.kt
interface HomeApi {
    suspend fun getHomeWidgets(): ResponseContainer<List<WidgetDto>>
}

// data/model/WidgetDto.kt
@Serializable
data class WidgetDto(val id: String, val type: String)

// data/model/HomeMapper.kt
object HomeMapper {
    fun toDomain(dto: WidgetDto): Widget = Widget(...)
}

// data/repository/HomeRepositoryImpl.kt
class HomeRepositoryImpl(private val api: HomeApi) : HomeRepository {
    override suspend fun getHomeWidgets(): Result<HomeData> {
        return api.getHomeWidgets()
            .map { HomeMapper.toDomain(it) }
    }
}
```

### 2. Domain Layer (`domain/`)

**Purpose**: Contains business logic and defines contracts for data layer.

**Contains**:
- Repository interfaces
- Use cases (business rules)
- Domain models
- Business validation logic

**Rules**:
- NO dependencies on other layers
- Pure Kotlin (no Android/iOS frameworks)
- All interfaces, use cases should be here
- Defines what the app does, not how it does it

**Example**:
```kotlin
// domain/HomeRepository.kt
interface HomeRepository {
    suspend fun getHomeWidgets(): Result<HomeData>
}

// domain/FetchHomeWidgetsUseCase.kt
class FetchHomeWidgetsUseCase(
    private val repository: HomeRepository
) {
    suspend fun execute(): Result<HomeData> {
        return repository.getHomeWidgets()
    }
}

// domain/HomeData.kt
data class HomeData(
    val widgets: List<Widget>,
    val nextPage: String?
)
```

### 3. Presentation Layer (`viewmodel/` or `presentation/`)

**Purpose**: Handles UI logic and state management.

**Contains**:
- ViewModels
- UI State classes
- UI Events
- Presentation-specific error handling

**Rules**:
- Depends on domain layer (uses use cases)
- Handles UI logic and state
- Converts domain models to UI models if needed
- No business logic here

**Example**:
```kotlin
// viewmodel/HomeViewModel.kt
class HomeViewModel(
    private val fetchHomeWidgetsUseCase: FetchHomeWidgetsUseCase
) : ViewModel() {
    private val _state = MutableStateFlow<HomeState>(HomeState.Loading)
    val state: StateFlow<HomeState> = _state.asStateFlow()

    fun loadWidgets() {
        viewModelScope.launch {
            fetchHomeWidgetsUseCase.execute()
                .onSuccess { data -> _state.value = HomeState.Success(data) }
                .onFailure { error -> _state.value = HomeState.Error(error) }
        }
    }
}

// viewmodel/HomeState.kt
sealed class HomeState {
    object Loading : HomeState()
    data class Success(val data: HomeData) : HomeState()
    data class Error(val error: Throwable) : HomeState()
}

// viewmodel/HomeEvent.kt
sealed class HomeEvent {
    object Refresh : HomeEvent()
    data class ItemClicked(val id: String) : HomeEvent()
}
```

### 4. Dependency Injection (`di/`)

**Purpose**: Wires dependencies together.

**Contains**:
- Koin modules
- Factory/Single definitions

**Example**:
```kotlin
// di/HomeModule.kt
val homeModule = module {
    // Data layer
    single<HomeApi> { HomeApiImpl(get()) }
    single<HomeRepository> { HomeRepositoryImpl(get()) }

    // Domain layer
    factory { FetchHomeWidgetsUseCase(get()) }

    // Presentation layer
    viewModel { HomeViewModel(get()) }
}
```

### 5. Router Layer (`router/` - Features Only)

**Purpose**: Handles navigation logic for feature modules.

**Contains**:
- Navigation interfaces
- Deep link handling

**Example**:
```kotlin
// router/HomeRouter.kt
interface HomeRouter {
    fun navigateToDetail(contentId: String)
    fun navigateToCategory(categoryId: String)
}
```

## Module-Specific Patterns

### Infrastructure Modules (storage, network, etc.)

Infrastructure modules can have simpler structures:

```
storage/src/commonMain/kotlin/ir/filmnet/storage/
├── SecureStorage.kt         # Interface
├── PreferencesStorage.kt    # Interface
└── di/
    └── StorageModule.kt
```

**Platform implementations**:
```
storage/src/androidMain/kotlin/ir/filmnet/storage/
├── SecureStorage.android.kt
├── PreferencesStorage.android.kt
└── di/
    └── StorageModule.android.kt
```

### Utility Modules (localization, validation, etc.)

Can be organized by feature grouping:

```
localization/src/commonMain/kotlin/ir/filmnet/localization/
├── domain/
│   ├── Language.kt
│   ├── LanguageManager.kt
│   └── model/
│       └── StringKey.kt
├── data/
│   ├── LanguagePreferences.kt
│   └── resources/
│       ├── EnglishStrings.kt
│       └── PersianStrings.kt
└── di/
    └── LocalizationModule.kt
```

## Naming Conventions

### Files

- **Repository Interface**: `[Feature]Repository.kt` (in `domain/`)
- **Repository Implementation**: `[Feature]RepositoryImpl.kt` (in `data/repository/`)
- **Use Case**: `[Action][Feature]UseCase.kt` (in `domain/`)
- **API Interface**: `[Feature]Api.kt` (in `data/config/`)
- **API Implementation**: `[Feature]ApiImpl.kt` (in `data/config/`)
- **DTO**: `[Model]Dto.kt` or `[Model]Response.kt` (in `data/model/`)
- **Mapper**: `[Feature]Mapper.kt` (in `data/model/`)
- **ViewModel**: `[Feature]ViewModel.kt` (in `viewmodel/` or `presentation/`)
- **State**: `[Feature]State.kt` (in `viewmodel/` or `presentation/`)
- **Event**: `[Feature]Event.kt` (in `viewmodel/` or `presentation/`)

### Classes

- Repository: `interface UserRepository`
- Repository Impl: `class UserRepositoryImpl : UserRepository`
- Use Case: `class LoginUserUseCase`
- ViewModel: `class HomeViewModel`
- State: `sealed class HomeState`
- Event: `sealed class HomeEvent`

## Common Violations to Avoid

### ❌ DON'T

1. **Don't put business logic in ViewModels**
   ```kotlin
   // BAD - in ViewModel
   fun validatePassword(password: String): Boolean {
       return password.length >= 8 && password.contains(Regex("[A-Z]"))
   }
   ```

2. **Don't expose DTOs to domain or presentation**
   ```kotlin
   // BAD
   interface HomeRepository {
       suspend fun getWidgets(): Result<WidgetDto>  // ❌ DTO in domain
   }
   ```

3. **Don't have domain depend on data/presentation**
   ```kotlin
   // BAD
   class FetchWidgetsUseCase(
       private val api: HomeApi  // ❌ Domain depending on data layer directly
   )
   ```

4. **Don't mix layers in same file/package**
   ```kotlin
   // BAD - Repository implementation in domain package
   package ir.filmnet.home.domain
   class HomeRepositoryImpl : HomeRepository  // ❌ Implementation in domain
   ```

5. **Don't use wrong directory names**
   ```kotlin
   // BAD
   data/dto/             // ❌ Should be data/model/
   presentation/state/   // ❌ Should be presentation/ or viewmodel/
   ```

### ✅ DO

1. **Put business logic in Use Cases**
   ```kotlin
   // GOOD - in domain/ValidatePasswordUseCase.kt
   class ValidatePasswordUseCase {
       fun execute(password: String): Boolean {
           return password.length >= 8 && password.contains(Regex("[A-Z]"))
       }
   }
   ```

2. **Map DTOs to domain models in data layer**
   ```kotlin
   // GOOD
   class HomeRepositoryImpl(private val api: HomeApi) : HomeRepository {
       override suspend fun getWidgets(): Result<HomeData> {
           return api.getWidgets()
               .map { dto -> HomeMapper.toDomain(dto) }  // ✅ Mapping in data layer
       }
   }
   ```

3. **Keep domain pure**
   ```kotlin
   // GOOD
   class FetchWidgetsUseCase(
       private val repository: HomeRepository  // ✅ Depends on interface
   )
   ```

## Testing Strategy

### Unit Tests

Each layer should have unit tests:

```kotlin
// domain/FetchHomeWidgetsUseCaseTest.kt
class FetchHomeWidgetsUseCaseTest {
    private val repository: HomeRepository = mockk()
    private val useCase = FetchHomeWidgetsUseCase(repository)

    @Test
    fun `execute returns success when repository succeeds`() = runTest {
        // Given
        val expectedData = HomeData(...)
        coEvery { repository.getHomeWidgets() } returns Result.success(expectedData)

        // When
        val result = useCase.execute()

        // Then
        assertTrue(result.isSuccess)
        assertEquals(expectedData, result.getOrNull())
    }
}
```

### Integration Tests

Test data layer with real/fake API:

```kotlin
// data/repository/HomeRepositoryImplTest.kt
class HomeRepositoryImplTest {
    private val api: HomeApi = FakeHomeApi()
    private val repository = HomeRepositoryImpl(api)

    @Test
    fun `getHomeWidgets maps DTOs correctly`() = runTest {
        // Test DTO -> Domain mapping
    }
}
```

## Migration Checklist

When refactoring an existing module:

- [ ] Create proper directory structure
- [ ] Move repository interfaces to `domain/`
- [ ] Move repository implementations to `data/repository/`
- [ ] Move DTOs to `data/model/`
- [ ] Rename `dto/` to `model/` if exists
- [ ] Move API interfaces/implementations to `data/config/`
- [ ] Extract business logic into Use Cases in `domain/`
- [ ] Move ViewModels to `viewmodel/` or `presentation/`
- [ ] Move State/Events/Errors to same package as ViewModel
- [ ] Update all imports
- [ ] Update Koin modules
- [ ] Run tests
- [ ] Update documentation

## Tools and Validation

### Gradle Task (Future)

Create a Gradle task to validate module structure:

```kotlin
tasks.register("validateArchitecture") {
    doLast {
        // Check for common violations
        // Check directory structure
        // Check naming conventions
    }
}
```

### Code Review Checklist

- [ ] Does this module follow the standard directory structure?
- [ ] Are all dependencies pointing inward (domain has no outward dependencies)?
- [ ] Are DTOs properly mapped to domain models?
- [ ] Is business logic in Use Cases, not ViewModels?
- [ ] Are repository interfaces in domain, implementations in data?
- [ ] Does naming follow conventions?

## Examples

### Well-Structured Module

✅ **features/home** - Perfect example to follow

### Modules Needing Refactoring

⚠️ **auth** - Has `state/`, `profile/`, `otp/`, `sso/` directories that should be reorganized

⚠️ **localization** - Manager implementation at root, needs restructuring

⚠️ **theme** - Similar to localization

## References

- Clean Architecture by Robert C. Martin
- [Android Architecture Guide](https://developer.android.com/topic/architecture)
- features/home module (reference implementation)

## Questions?

If unsure about where something belongs:
1. Is it a business rule? → `domain/`
2. Is it data fetching/storage? → `data/`
3. Is it UI logic? → `viewmodel/` or `presentation/`
4. Is it wiring dependencies? → `di/`
5. Is it platform-specific storage? → Infrastructure module (e.g., `storage/`)

**Remember**: When in doubt, look at the `features/home` module!
