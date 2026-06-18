---
tags:
  - filmnet
  - tech
aliases:
  - "ARCHITECTURE REFACTORING PLAN"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/ARCHITECTURE_REFACTORING_PLAN.md
source_sha: 59984d4389d48af9771275145d5987c0b5dfb3ff03f335b56255c01f6cbccf1a
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Architecture Refactoring Plan

## Status: Build Successful ✅

All modules currently build and function correctly. This document outlines recommended refactorings to align all modules with clean architecture standards as demonstrated in `features/home`.

## Priority Levels

- 🔴 **High**: Significant architectural violations
- 🟡 **Medium**: Minor inconsistencies
- 🟢 **Low**: Nice-to-have improvements

## Module Analysis

### ✅ features/home - Reference Implementation

**Status**: Perfect clean architecture implementation

**Structure**:
```
features/home/src/commonMain/kotlin/
├── data/
│   ├── config/     (API)
│   ├── model/      (DTOs, Mappers)
│   └── repository/ (Repository implementations)
├── domain/
│   ├── *Repository.kt (Interfaces)
│   ├── *UseCase.kt
│   └── *.kt (Domain models)
├── viewmodel/
│   ├── *ViewModel.kt
│   ├── *State.kt
│   ├── *Event.kt
│   └── *Error.kt
├── di/
│   └── *Module.kt
└── router/
    └── *Router.kt
```

**Use this as reference for all modules!**

---

### 🟡 auth - Needs Reorganization

**Current Issues**:
1. `state/` directory should be in `viewmodel/`
2. `profile/` directory should be in `domain/`
3. Files are correctly in `data/model/` ✅ (was `dto/`)

**Current Structure**:
```
auth/src/commonMain/kotlin/ir/filmnet/auth/
├── data/
│   ├── config/     ✅
│   ├── model/      ✅ (good!)
│   └── repository/ ✅
├── domain/
│   ├── *Repository.kt    ✅
│   └── *UseCase.kt       ✅
├── viewmodel/
│   ├── AuthViewModel.kt  ✅
│   ├── AuthState.kt      ✅
│   ├── AuthEvent.kt      ✅
│   └── AuthError.kt      ✅
├── state/
│   └── AuthStateManager.kt  ⚠️ Should be in viewmodel/
├── profile/
│   ├── PINValidator.kt      ⚠️ Should be in domain/
│   └── ProfileConfig.kt     ⚠️ Should be in domain/
└── di/
    └── AuthModule.kt         ✅
```

**Recommended Changes**:

**Step 1**: Move AuthStateManager
```bash
# Move file
mv auth/src/commonMain/kotlin/ir/filmnet/auth/state/AuthStateManager.kt \
   auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/

# Update package in file
sed -i '' 's/package ir.filmnet.auth.state/package ir.filmnet.auth.viewmodel/' \
   auth/src/commonMain/kotlin/ir/filmnet/auth/viewmodel/AuthStateManager.kt

# Update imports across module
find auth/src -name "*.kt" -exec sed -i '' \
   's/import ir.filmnet.auth.state.AuthStateManager/import ir.filmnet.auth.viewmodel.AuthStateManager/' {} \;

# Remove empty directory
rmdir auth/src/commonMain/kotlin/ir/filmnet/auth/state
```

**Step 2**: Move PINValidator and ProfileConfig
```bash
# Move files
mv auth/src/commonMain/kotlin/ir/filmnet/auth/profile/PINValidator.kt \
   auth/src/commonMain/kotlin/ir/filmnet/auth/domain/

mv auth/src/commonMain/kotlin/ir/filmnet/auth/profile/ProfileConfig.kt \
   auth/src/commonMain/kotlin/ir/filmnet/auth/domain/

# Update packages
sed -i '' 's/package ir.filmnet.auth.profile/package ir.filmnet.auth.domain/' \
   auth/src/commonMain/kotlin/ir/filmnet/auth/domain/PINValidator.kt

sed -i '' 's/package ir.filmnet.auth.profile/package ir.filmnet.auth.domain/' \
   auth/src/commonMain/kotlin/ir/filmnet/auth/domain/ProfileConfig.kt

# Update imports
find auth/src -name "*.kt" -exec sed -i '' \
   's/import ir.filmnet.auth.profile.PINValidator/import ir.filmnet.auth.domain.PINValidator/' {} \;

find auth/src -name "*.kt" -exec sed -i '' \
   's/import ir.filmnet.auth.profile.ProfileConfig/import ir.filmnet.auth.domain.ProfileConfig/' {} \;

# Remove empty directory
rmdir auth/src/commonMain/kotlin/ir/filmnet/auth/profile
```

**Step 3**: Build and test
```bash
./gradlew :auth:build
./gradlew :auth:test
```

**Priority**: 🟡 Medium (works fine, but inconsistent with standards)

---

### 🟡 storage - Simple Infrastructure Module

**Current Structure**:
```
storage/src/commonMain/kotlin/ir/filmnet/storage/
├── SecureStorage.kt           ✅ (expect class)
├── PreferencesStorage.kt      ✅ (expect class)
└── di/
    └── StorageModule.kt       ✅
```

**Assessment**: ✅ Perfect for an infrastructure module. No changes needed.

**Platform implementations**:
```
storage/src/androidMain/kotlin/ir/filmnet/storage/
├── SecureStorage.android.kt   ✅
├── PreferencesStorage.android.kt ✅
└── di/
    └── StorageModule.android.kt  ✅

storage/src/appleMain/kotlin/ir/filmnet/storage/
├── SecureStorage.ios.kt       ✅
├── PreferencesStorage.ios.kt  ✅
└── di/
    └── StorageModule.ios.kt   ✅
```

**Priority**: 🟢 None (perfect as-is)

---

### 🟡 session - Domain-Focused Module

**Current Structure**:
```
session/src/commonMain/kotlin/ir/filmnet/session/
├── SessionManager.kt          ✅ (interface)
├── SessionManagerImpl.kt      ✅ (implementation)
└── di/
    └── SessionModule.kt       ✅
```

**Assessment**: ✅ Good for a focused domain module. Could optionally add data/ layer if complexity grows.

**Optional Future Structure**:
```
session/src/commonMain/kotlin/ir/filmnet/session/
├── domain/
│   └── SessionManager.kt      (interface)
├── data/
│   └── SessionManagerImpl.kt  (implementation)
└── di/
    └── SessionModule.kt
```

**Priority**: 🟢 Low (works well, optional improvement)

---

### 🔴 localization - Needs Full Restructuring

**Current Issues**:
1. Files scattered at root level
2. No clear layer separation
3. Manager implementation mixed with interface

**Current Structure**:
```
localization/src/commonMain/kotlin/ir/filmnet/localization/
├── Language.kt                   ⚠️ Should be in domain/
├── LanguageManager.kt            ⚠️ Should be in domain/
├── LanguageManagerImpl.kt        ⚠️ Should be in data/
├── LanguagePreferences.kt        ⚠️ Should be in data/
├── PlatformLocaleDetector.kt     ⚠️ Should be in data/
├── StringKey.kt                  ⚠️ Should be in domain/
├── StringResources.kt            ⚠️ Should be in domain/
├── resources/
│   ├── EnglishStrings.kt         ⚠️ Should be in data/resources/
│   └── PersianStrings.kt         ⚠️ Should be in data/resources/
└── di/
    └── LocalizationModule.kt      ✅
```

**Recommended Structure**:
```
localization/src/commonMain/kotlin/ir/filmnet/localization/
├── domain/
│   ├── Language.kt               (enum/data class)
│   ├── LanguageManager.kt        (interface)
│   ├── StringKey.kt              (enum)
│   └── StringResources.kt        (interface/data)
├── data/
│   ├── LanguageManagerImpl.kt
│   ├── LanguagePreferences.kt
│   ├── PlatformLocaleDetector.kt
│   └── resources/
│       ├── EnglishStrings.kt
│       └── PersianStrings.kt
└── di/
    └── LocalizationModule.kt
```

**Migration Steps**:

```bash
# Create structure
mkdir -p localization/src/commonMain/kotlin/ir/filmnet/localization/domain
mkdir -p localization/src/commonMain/kotlin/ir/filmnet/localization/data/resources

# Move domain files
mv localization/src/commonMain/kotlin/ir/filmnet/localization/Language.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/domain/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/LanguageManager.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/domain/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/StringKey.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/domain/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/StringResources.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/domain/

# Move data files
mv localization/src/commonMain/kotlin/ir/filmnet/localization/LanguageManagerImpl.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/data/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/LanguagePreferences.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/data/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/PlatformLocaleDetector.kt \
   localization/src/commonMain/kotlin/ir/filmnet/localization/data/

mv localization/src/commonMain/kotlin/ir/filmnet/localization/resources/* \
   localization/src/commonMain/kotlin/ir/filmnet/localization/data/resources/

# Update packages (in each moved file)
# domain files: package ir.filmnet.localization.domain
# data files: package ir.filmnet.localization.data
# resources: package ir.filmnet.localization.data.resources

# Update imports across module and dependent modules
# Run build to find remaining import issues
```

**Priority**: 🔴 High (significant architectural inconsistency)

---

### 🔴 theme - Similar to Localization

**Current Issues**:
1. Files scattered at root level
2. No clear layer separation

**Current Structure**:
```
designSystem/theme/src/commonMain/kotlin/ir/filmnet/theme/
├── AppTheme.kt                   ⚠️ Should be in domain/
├── ThemeMode.kt                  ⚠️ Should be in domain/
├── LayoutDirection.kt            ⚠️ Should be in domain/
├── ThemeManager.kt               ⚠️ Should be in domain/
├── ThemeManagerImpl.kt           ⚠️ Should be in data/
├── ThemePreferences.kt           ⚠️ Should be in data/
├── PlatformThemeDetector.kt      ⚠️ Should be in data/
├── ColorPalette.kt               ⚠️ Should be in domain/
├── ColorPalettes.kt              ⚠️ Should be in domain/
├── ColorPaletteRepository.kt     ⚠️ Should be in domain/
├── ColorUtils.kt                 ⚠️ Should be in domain/utils/
└── di/
    └── ThemeModule.kt             ✅
```

**Recommended Structure**:
```
designSystem/theme/src/commonMain/kotlin/ir/filmnet/theme/
├── domain/
│   ├── AppTheme.kt
│   ├── ThemeMode.kt
│   ├── LayoutDirection.kt
│   ├── ThemeManager.kt           (interface)
│   ├── ColorPalette.kt
│   ├── ColorPalettes.kt
│   ├── ColorPaletteRepository.kt (interface)
│   └── ColorUtils.kt
├── data/
│   ├── ThemeManagerImpl.kt
│   ├── ThemePreferences.kt
│   ├── PlatformThemeDetector.kt
│   └── ColorPaletteRepositoryImpl.kt (if needed)
└── di/
    └── ThemeModule.kt
```

**Priority**: 🔴 High (significant architectural inconsistency)

---

## Implementation Strategy

### Phase 1: Documentation (✅ Complete)
- [x] Create CLEAN_ARCHITECTURE_STANDARDS.md
- [x] Create this refactoring plan
- [x] Document current state

### Phase 2: Low-Risk Refactorings (Recommended Next)
1. **auth module** (🟡 Medium priority)
   - Move 3 files
   - Update packages and imports
   - Low risk, high consistency gain

2. **Test builds after each change**
   ```bash
   ./gradlew :auth:build :auth:test
   ```

### Phase 3: High-Impact Refactorings (Plan Carefully)
1. **localization module** (🔴 High priority)
   - Affects many consuming modules
   - Requires import updates across codebase
   - Plan migration window

2. **theme module** (🔴 High priority)
   - Similar to localization
   - Update all UI code imports

### Phase 4: Optional Improvements (Future)
1. **session module** - Add data/domain split if needed
2. **Add architecture validation** - Gradle task to enforce standards
3. **Update developer onboarding** - Reference clean architecture

## Testing Strategy

For each refactoring:

1. **Unit Tests**: Ensure existing tests pass
   ```bash
   ./gradlew :module:test
   ```

2. **Build Verification**: Ensure module builds
   ```bash
   ./gradlew :module:build
   ```

3. **Integration Tests**: Test with consuming modules
   ```bash
   ./gradlew build
   ```

4. **Manual Testing**: Test features on device/simulator

## Rollback Plan

Each refactoring should be:
1. Done in a separate feature branch
2. Committed incrementally (file moves, then package updates, then import updates)
3. Easily revertible if issues arise

```bash
# Example workflow
git checkout -b refactor/auth-clean-architecture
# Make changes
git add .
git commit -m "refactor(auth): move AuthStateManager to viewmodel layer"
# Test
./gradlew :auth:build :auth:test
# If successful, continue. If not, easy to revert:
git reset --hard HEAD~1
```

## Success Metrics

- ✅ All modules follow consistent structure
- ✅ All modules build successfully
- ✅ All tests pass
- ✅ New developers can easily understand module organization
- ✅ Architecture rules are documented and enforced

## Current Status Summary

| Module | Status | Priority | Estimated Effort |
|--------|--------|----------|------------------|
| features/home | ✅ Perfect | - | - |
| storage | ✅ Good | 🟢 None | - |
| session | ✅ Good | 🟢 Low | 1 hour (optional) |
| auth | ⚠️ Minor issues | 🟡 Medium | 2 hours |
| localization | ❌ Needs work | 🔴 High | 4 hours |
| theme | ❌ Needs work | 🔴 High | 4 hours |

**Total estimated refactoring time**: ~10-12 hours
**Recommended approach**: Incremental, one module at a time

## Conclusion

The codebase is currently **functional and building successfully**. These refactorings are about:
1. **Consistency** - Making all modules follow the same pattern
2. **Maintainability** - Easier for new developers to understand
3. **Standards** - Following established clean architecture principles

**Recommendation**: Execute refactorings incrementally during low-activity periods, one module per sprint, with thorough testing at each step.

**Current Priority**:
1. Keep current code working ✅
2. Document standards (done) ✅
3. Refactor auth (medium priority) - Next
4. Refactor localization & theme (high priority) - After auth
