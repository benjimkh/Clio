---
tags:
  - filmnet
  - tech
aliases:
  - "SWIFT KMP API"
cssclasses:
  - team-tech
  - clio-mirror
team: Tech
topic: root
source_repo: filmnet-kmp
source_path: docs/architecture/SWIFT_KMP_API.md
source_sha: 99cc34bd3184031335adebe86f00ac09f73977093ad4c4b3d082971718907665
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Swift / KMP exported API guidelines

**Status:** Living document (2026-05). Applies to types exported through the `Shared` framework to `iosApp`.

## Prefer for Swift-facing types

| Kotlin | Swift interop |
|--------|----------------|
| `data class` | Stable properties, easy to read |
| `enum class` | `switch` / equality without `is` chains |
| `interface` + single impl | Callbacks from Swift when needed |

## Avoid or wrap before Swift

| Kotlin | Why | Mitigation |
|--------|-----|------------|
| `sealed class` hierarchies | Becomes many subclasses; `is` / `as?` heavy in Swift | Map to `enum` + `data class` in Kotlin (`*EffectDescriptor`, `*Kind`) |
| `SharedFlow<*Event>` consumed in Swift | Event types leak to Swift | Handle in Kotlin wrapper or map events in wrapper via `toDescriptor()` |
| Generic sealed widgets (`Widget`) | Required for JSON; document as exception | Swift uses type checks sparingly; prefer derived UI state in wrapper |

## Current exceptions (intentional)

- `AuthState`, `Widget`, `FeatureError` — widely used; migrate incrementally.
- `VideoContentDetailEvent` — Swift uses `VideoContentDetailEventDescriptor` + `toDescriptor()` (see `VideoContentDetailEventDescriptor.kt`).

## New feature checklist

1. State: `data class` + `companion initial()`.
2. One-off UI effects: `enum class FooEffectKind` + `data class FooEffectDescriptor` (not `sealed class FooEvent` in Swift).
3. ViewModel factories: register in `DIHelper` / `*ViewModelFactory.kt`; iOS uses `KmpViewModelStore` + `IosViewModelStoreOwner`.
4. Do not add commerce/player logic to `core:auth`.
