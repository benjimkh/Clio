---
tags:
  - filmnet
  - tech
aliases:
  - "ARCHITECTURE SUMMARY"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/ARCHITECTURE_SUMMARY.md
source_sha: 704383bd1528f7870c20611f458a21f515fad78347c32d5469723598819dbc52
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Filmnet Architecture Summary

## Overview

This document provides a comprehensive overview of the Filmnet application architecture, including recent refactorings and clean architecture standards.

## Architecture Principles

The Filmnet codebase follows **Clean Architecture** principles:

1. **Dependency Inversion**: Dependencies point inward toward the domain layer
2. **Separation of Concerns**: Clear boundaries between layers
3. **Framework Independence**: Business logic independent of UI/platform frameworks
4. **Testability**: Each layer can be tested independently

## Module Organization

### Core Modules

#### Infrastructure Layer

**:storage** - Platform-agnostic storage abstraction
- `SecureStorage`: Encrypted storage (Keychain on iOS, EncryptedSharedPreferences on Android)
- `PreferencesStorage`: Preference storage (UserDefaults on iOS, SharedPreferences on Android)
- Used by: session, localization, theme, and other modules

**:core:session** - Session management
- `SessionManager`: Manages user and profile sessions
- `SessionManagerImpl`: Implementation using SecureStorage
- Used by: auth module

**:core:models** - Shared data models
- Auth models (Token, User, Profile, AuthError, etc.)
- Common models across modules
- Used by: auth, session, and feature modules

**:network** - Network layer
- HTTP client configuration
- Common network utilities
- Error handling
- Used by: all modules that make API calls

### Feature Modules

**:features:home** - Home screen feature ⭐ Reference Implementation
- Perfect clean architecture structure
- Use as reference for all new features
- Structure:
  ```
  domain/     - Business logic, use cases, repository interfaces
  data/       - API, DTOs, repository implementations
  viewmodel/  - UI state management
  di/         - Dependency injection
  router/     - Navigation
  ```

**:features:user-activity** - User activity tracking
- Follows home module pattern

### Business Logic Modules

**:core:auth** - Authentication and authorization
- Login (OTP, Password, SSO)
- Profile management
- Token management via session module
- Multi-profile support with PIN protection
- Structure: Mostly follows clean architecture (minor inconsistencies documented)

**:core:player** - Video player
- Playback controls
- Buffering strategy
- Platform-specific implementations

**:analytics** - Analytics tracking
- Event tracking
- User behavior analytics

**:validation** - Input validation
- Phone number validation
- Form validation
- Business rule validation

**:core:imagecache** - Image caching
- Image loading and caching
- Memory and disk cache management

### UI/Design Modules

**:designSystem** - Design system components
- **:designSystem:theme** - Theme management
- **:designSystem:typography** - Typography system
- **:designSystem:sizing** - Spacing, icon sizes, and layout dimensions
- **:designSystem:icons** - Icon components
- **:designSystem:components** - Reusable UI components

**:localization** - Internationalization
- Language management (Persian, English)
- String resources
- Locale detection

**:core:accessibility** - Accessibility features
- High contrast mode
- Screen reader support
- Accessibility utilities

### Application Modules

**:apps:androidMobileApp** - Android mobile application
**:apps:androidTVapp** - Android TV application
**:iosApp** - iOS application
**:apps:webApp** - Web application
**:tvOSApp** - tvOS application
**:shared** - Shared Kotlin Multiplatform code

## Recent Refactorings

### 1. Storage Module Extraction

**What Changed**:
- Created dedicated `:storage` module
- Extracted `SecureStorage` from auth module
- Consolidated `PreferencesStorage` implementations from localization and theme

**Benefits**:
- Single source of truth for storage
- Reusable across all modules
- Eliminated 4+ duplicate implementations
- Better testability

**Files**:
- `storage/README.md` - Complete documentation
- `storage/src/commonMain/kotlin/ir/filmnet/storage/`

### 2. Session Module Extraction

**What Changed**:
- Created dedicated `:core:session` module
- Extracted `SessionManager` from auth module
- Moved auth models (Token, User, Profile) to `:models` module

**Benefits**:
- Clean separation of session management from auth business logic
- Reusable session management
- Clearer dependencies (auth → session → storage)

**Files**:
- `session/README.md` - Complete documentation
- `session/src/commonMain/kotlin/ir/filmnet/session/`

### 3. Model Consolidation

**What Changed**:
- Moved auth models from `ir.filmnet.auth.models` to `ir.filmnet.models.auth`
- Centralized in `:models` module
- Updated all imports across codebase

**Benefits**:
- Shared models across modules
- No circular dependencies
- Clear model ownership

## Clean Architecture Standards

### Standard Module Structure

```
module/src/commonMain/kotlin/ir/filmnet/[module]/
├── domain/                  # Business logic (pure Kotlin)
│   ├── *Repository.kt      # Repository interfaces
│   ├── *UseCase.kt         # Business rules
│   └── *.kt                # Domain models
├── data/                    # Data sources
│   ├── config/             # API interfaces/implementations
│   ├── model/              # DTOs, mappers
│   └── repository/         # Repository implementations
├── viewmodel/               # or presentation/
│   ├── *ViewModel.kt
│   ├── *State.kt
│   ├── *Event.kt
│   └── *Error.kt
├── di/                      # Dependency injection
│   └── *Module.kt
└── router/                  # Navigation (features only)
    └── *Router.kt
```

### Layer Rules

**Domain Layer**:
- ✅ NO dependencies on other layers
- ✅ Pure Kotlin only
- ✅ Contains business logic
- ✅ Defines repository interfaces

**Data Layer**:
- ✅ Implements domain repository interfaces
- ✅ Handles API calls, caching, persistence
- ✅ Maps DTOs to domain models
- ❌ Never exposes DTOs to other layers

**Presentation/ViewModel Layer**:
- ✅ Depends on domain layer (uses use cases)
- ✅ Manages UI state
- ❌ NO business logic here

### Naming Conventions

- Repository Interface: `[Feature]Repository.kt` (in `domain/`)
- Repository Impl: `[Feature]RepositoryImpl.kt` (in `data/repository/`)
- Use Case: `[Action][Feature]UseCase.kt` (in `domain/`)
- API: `[Feature]Api.kt` (in `data/config/`)
- DTO: `[Model]Dto.kt` or `[Model]Response.kt` (in `data/model/`)
- ViewModel: `[Feature]ViewModel.kt` (in `viewmodel/`)

## Module Dependency Graph

```
┌──────────────┐
│    Models    │
│              │
│ • Auth Models│
│ • Common     │
└──────┬───────┘
       │
       │
┌──────▼───────┐
│   Storage    │◄───────────────┐
│              │                │
│ • Secure     │                │
│ • Preferences│                │
└──────┬───────┘                │
       │                        │
       │                        │
┌──────▼───────┐                │
│   Session    │                │
│              │                │
│ • Sessions   │                │
└──────┬───────┘                │
       │                        │
       │                        │
┌──────▼───────┐     ┌──────────┴───┐     ┌─────────────┐
│     Auth     │     │ Localization │     │    Theme    │
│              │     │              │     │             │
│ • Login      │     │ • Languages  │     │ • Themes    │
│ • Profiles   │     └──────────────┘     └─────────────┘
└──────┬───────┘
       │
       │
┌──────▼───────────────────────────────────┐
│         Feature Modules                   │
│                                           │
│  • Home  • UserActivity  • etc.          │
└───────────────────────────────────────────┘
```

## Documentation

### Core Documentation

- **CLEAN_ARCHITECTURE_STANDARDS.md** - Complete clean architecture guide
- **ARCHITECTURE_REFACTORING_PLAN.md** - Step-by-step refactoring plan
- **REFACTORING_SUMMARY.md** - Recent refactoring changes
- **This file** - Overall architecture summary

### Module Documentation

- `storage/README.md` - Storage module guide
- `session/README.md` - Session module guide
- `auth/README.md` - Auth module guide
- `features/home/` - Reference implementation (no README needed, code is self-documenting)

## Build Status

### ✅ All Modules Building Successfully

```bash
# Core modules
./gradlew :core:storage:build      # ✅ SUCCESS
./gradlew :core:session:build      # ✅ SUCCESS
./gradlew :core:models:build       # ✅ SUCCESS
./gradlew :core:network:build      # ✅ SUCCESS

# Business logic modules
./gradlew :core:auth:build         # ✅ SUCCESS
./gradlew :core:localization:build # ✅ SUCCESS
./gradlew :core:player:build       # ✅ SUCCESS

# Design system modules
./gradlew :designSystem:theme:build        # ✅ SUCCESS
./gradlew :designSystem:typography:build   # ✅ SUCCESS
./gradlew :designSystem:components:build   # ✅ SUCCESS

# Feature modules
./gradlew :features:home:build            # ✅ SUCCESS
./gradlew :features:user-activity:build   # ✅ SUCCESS

# Full build
./gradlew build               # ✅ SUCCESS
```

## Module Status Assessment

| Module | Clean Architecture | Priority | Notes |
|--------|-------------------|----------|-------|
| features/home | ✅ Perfect | - | Reference implementation |
| storage | ✅ Excellent | - | Infrastructure module |
| session | ✅ Excellent | - | Domain-focused |
| models | ✅ Excellent | - | Data models only |
| network | ✅ Good | - | Infrastructure |
| auth | ⚠️ Good | 🟡 Medium | Minor structure issues (see refactoring plan) |
| localization | ⚠️ Acceptable | 🔴 High | Needs restructuring (documented) |
| theme | ⚠️ Acceptable | 🔴 High | Needs restructuring (documented) |
| player | ✅ Good | - | - |
| analytics | ✅ Good | - | - |
| validation | ✅ Good | - | - |

## Getting Started

### For New Developers

1. **Read** `CLEAN_ARCHITECTURE_STANDARDS.md`
2. **Study** `features/home` module as reference
3. **Review** this architecture summary
4. **Follow** the patterns when creating new features

### Creating a New Feature Module

1. Use `features/home` as template
2. Follow the standard directory structure:
   ```
   domain/ → data/ → viewmodel/ → di/ → router/
   ```
3. Keep domain layer pure (no framework dependencies)
4. Map DTOs to domain models in data layer
5. Business logic goes in UseCases, not ViewModels

### Creating a New Infrastructure Module

1. Keep it simple (like `storage` or `session`)
2. Provide clear interfaces
3. Platform-specific implementations in androidMain/appleMain
4. Document in README.md

## Testing Strategy

### Unit Tests
- Domain layer: Test business logic
- Data layer: Test mappers and repository implementations
- ViewModel layer: Test state management

### Integration Tests
- Test cross-module interactions
- Test with fake/mock dependencies

### E2E Tests
- Test complete user flows
- Platform-specific (Android/iOS)

## Migration Guide

### For Existing Code

**Import Updates** (already applied):
```kotlin
// Old
import ir.filmnet.auth.session.SessionManager
import ir.filmnet.auth.models.Token

// New
import ir.filmnet.session.SessionManager
import ir.filmnet.models.auth.Token
```

**Koin Initialization**:
```kotlin
startKoin {
    modules(
        platformStorageModule(),  // Add
        sessionModule(),           // Add
        authModule(),
        localizationModule,
        themeModule,
        // ... other modules
    )
}
```

## Future Improvements

### Planned (See ARCHITECTURE_REFACTORING_PLAN.md)
1. Refactor auth module (move state/ and profile/ files)
2. Restructure localization module
3. Restructure theme module
4. Add architecture validation Gradle task

### Possible
1. Add DataStore support (Android)
2. Add storage metrics/analytics
3. Create module templates/generators
4. Add architecture documentation generator

## Key Takeaways

### What We Have
✅ Clean, modular architecture
✅ Clear separation of concerns
✅ Reusable infrastructure modules
✅ Consistent patterns (mostly)
✅ Well-documented standards
✅ All modules building successfully

### What's Next
🔄 Continue refactoring to full clean architecture (see refactoring plan)
🔄 Keep improving module consistency
🔄 Maintain documentation

### Golden Rules
1. **Follow features/home pattern** for all new features
2. **Keep domain pure** - no framework dependencies
3. **Map DTOs in data layer** - never expose to domain/presentation
4. **Business logic in UseCases** - not in ViewModels
5. **When in doubt, check the docs** or ask!

## Questions?

- Architecture: See `CLEAN_ARCHITECTURE_STANDARDS.md`
- Refactoring: See `ARCHITECTURE_REFACTORING_PLAN.md`
- Storage: See `storage/README.md`
- Session: See `session/README.md`
- Auth: See `auth/README.md`
- Reference: Study `features/home`

---

**Last Updated**: November 2025
**Status**: All modules building ✅
**Next Steps**: See ARCHITECTURE_REFACTORING_PLAN.md
