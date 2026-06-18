---
tags:
  - filmnet
  - mobile
aliases:
  - "DOUBLE SHARED PATTERN VERIFICATION"
cssclasses:
  - team-mobile
  - clio-mirror
team: Mobile
topic: ios
source_repo: filmnet-kmp
source_path: docs/ios/DOUBLE_SHARED_PATTERN_VERIFICATION.md
source_sha: 773f6567dbfde850833057befd6d861633a327a43c07f6212ec5cce3f957b9ca
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Double `.shared` Pattern Verification ✅

## Issue Summary

The problem was having **double `.shared`** calls in Swift code:
```swift
// ❌ WRONG - Double .shared
Shared.PhoneNumberValidator.shared.formatIranianPhoneNumber(input: input)
```

## Solution Pattern

Extensions wrap the Kotlin singleton bridge, so you can use static methods without `.shared`:
```swift
// ✅ CORRECT - Clean API, no .shared
PhoneNumberValidator.format(newValue)
```

## Verification Results

### ✅ Code Verification - NO Double `.shared` Found

**Searched for:** `Shared\.[A-Z][a-zA-Z]*\.shared\.` pattern

**Result:** **0 instances found** in actual Swift code ✅

All Kotlin singleton objects follow the correct pattern:

1. **PhoneNumberValidator** ✅
   - Usage: `PhoneNumberValidator.format(newValue)` 
   - Extension wraps `.shared` internally

2. **DIHelper** ✅
   - Usage: `DIHelper.initialize(...)`
   - Extension wraps `.shared` internally

3. **FilmnetAssets.Images & Icons** ✅
   - Usage: `FilmnetAssets.Images.logo`, `FilmnetAssets.Icons.getResourceName(icon)`
   - Extensions wrap `.shared` internally

4. **Spacing, Size, CornerRadius** ✅
   - Usage: `FilmnetSpacing.medium`, `FilmnetSize.iconSmall`
   - Wrapper structs wrap `.shared` internally

### ⚠️ Documentation Updated

**Found:** 4 instances in `docs/standards/CODING_STANDARDS.md` showing incorrect double `.shared` pattern

**Fixed:** Updated documentation to show correct patterns:
- ❌ Old: `Shared.Spacing.shared.medium`
- ✅ New: `FilmnetSpacing.medium`

- ❌ Old: `Shared.TextStyle.shared.HEADLINE_LARGE`
- ✅ New: `.filmnetTypography(.headlineLarge)`

- ❌ Old: `Shared.FilmnetAssets.Icons.shared.home`
- ✅ New: `FilmnetAssets.Icons.getResourceName(icon)`

## Pattern Examples

### ✅ Correct Patterns in Code

```swift
// PhoneNumberValidator - Static methods
phoneNumber = PhoneNumberValidator.format(newValue)
PhoneNumberValidator.isValid(phoneNumber)

// DIHelper - Static methods
DIHelper.initialize(...)
DIHelper.isInitialized()

// FilmnetAssets - Static properties/methods
FilmnetAssets.Images.logo
FilmnetAssets.Icons.getResourceName(icon)

// Spacing - Wrapper structs
FilmnetSpacing.medium
FilmnetSize.iconSmall
```

### ❌ Double `.shared` Pattern (NOT FOUND IN CODE)

```swift
// These patterns are NOT used anywhere in the codebase:
Shared.PhoneNumberValidator.shared.format(...)  // ❌ Not found
Shared.DIHelper.shared.initialize(...)         // ❌ Not found
Shared.Spacing.shared.medium                    // ❌ Not found
```

## Conclusion

**✅ VERIFICATION COMPLETE**

- **Code:** ✅ No double `.shared` patterns found
- **Documentation:** ✅ Updated to show correct patterns
- **Pattern Compliance:** ✅ 100% - All Kotlin singletons use extensions/wrappers

The Swift-idiomatic pattern is correctly applied throughout the project. All Kotlin singleton objects are accessed via extensions or wrapper structs that hide the `.shared` requirement.

---

**Last Verified:** 2025-01-27
**Pattern:** Single `.shared` (hidden in extensions/wrappers)
