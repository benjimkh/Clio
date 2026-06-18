---
tags:
  - filmnet
  - general
aliases:
  - "CATEGORY DETAIL PAGINATION"
cssclasses:
  - team-general
  - clio-mirror
team: General
topic: pagination
source_repo: filmnet-kmp
source_path: docs/guides/pagination/CATEGORY_DETAIL_PAGINATION.md
source_sha: 6bd73dccf21c4f911958382a375165e067bfaa62c0a9839423f3210f5b6630d6
synced_at: 2026-06-10T09:01:38+00:00
upstream_status: active
clio_mirror: true
---

# Category detail pagination

Guide for the category screen video grid (`CategoryDetailView` / `CategoryDetailScreen`) and its `next_url` / `videos_next_url` pagination. Read this before changing category pagination or copying patterns from Home/Search.

**Related:** general list pagination in [PAGINATION_GUIDE.md](./PAGINATION_GUIDE.md); prefetch patterns in [PREFETCH_PAGINATION.md](./PREFETCH_PAGINATION.md). Widget header navigation (`get_by_filter`) is documented in commit `8b51243` and [WidgetNavigationResolver](../core/models/src/commonMain/kotlin/ir/filmnet/models/models/common/navigation/WidgetNavigationResolver.kt) (legacy parity with Filmnet Old `BaseMainViewModel`).

---

## Symptoms we hit (2026)

| Symptom | Typical cause |
|--------|----------------|
| Scrolling to the bottom never loads more | `meta.next_url` was read but API sends **`meta.videos_next_url`** on the first category response |
| Opening the page immediately loads page 2, 3, … | UI triggers `loadMore` on first layout (`onAppear` on all rows, scroll geometry without a min-scroll guard) |
| `LazyVGrid` “fix” still broken | `LazyVGrid` inside `ScrollView` often does not lazy-load; `onAppear` on bottom cells still unreliable |

---

## API contract (category detail)

**First request:** `GET /api-v2/categories/{id}`

- Videos are in `data.videos`.
- Pagination for that grid is in **`meta.videos_next_url`**, not always `meta.next_url`.

Example (abbreviated):

```json
{
  "data": { "id": "…", "videos": [ … ] },
  "meta": {
    "remaining_items_count": 2128,
    "videos_next_url": "/video-contents?offset=20&count=20&categories=…"
  }
}
```

**Follow-up pages:** `GET` the normalized path from `videos_next_url` / `next_url` → `ApiResponse<List<Content>>`. Further pages use **`meta.next_url`** as usual.

### Legacy Android mapping

Filmnet Old (`MetaResponseModel`) maps one field from several JSON names:

```kotlin
@SerializedName("next_url", alternate = ["nextUrl", "videos_next_url", "videosNextUrl"])
val nextUrl: String?
```

KMP mirrors that on `Meta.nextUrl`:

```kotlin
@SerialName("next_url")
@JsonNames("videos_next_url", "videosNextUrl", "nextUrl")
val nextUrl: String?
```

**Do not** add a separate `videosNextUrl` property unless the API starts sending both with different meanings.

### `hasMore` on category detail

`CategoryDetailMapper` treats pagination as “there is a next URL”, not `Meta.hasMore` (which also requires `remaining_items_count > 0`). The API often sends `remaining_items_count` with `videos_next_url`; both can be present, but **`nextPageUrl` non-blank is the source of truth** for the category grid.

---

## Shared KMP flow

| Piece | Role |
|-------|------|
| `CategoryDetailMapper.toDomain()` | Reads `meta.nextUrl` (includes `videos_next_url` via `@JsonNames`), normalizes path for `CategoryDetailApi` |
| `CategoryDetailViewModel.loadMoreVideos()` | Guard with `CategoryDetailState.canLoadMore()` (`!nextPageUrl.isNullOrBlank()`, not loading) |
| `LoadMoreCategoryDetailUseCase` | `GET` next path → append `videos` |
| `CategoryDetailRepositoryImpl` | Keeps `currentCategory` for next-page mapping |

Tests:

- `features/categoryDetail/.../CategoryDetailMapperTest.kt`
- `core/models/.../MetaTest.kt` (`videos_next_url` deserializes into `nextUrl`)

---

## iOS: when to load the next page

**File:** `apps/iosApp/iosApp/features/CategoryDetail/CategoryDetailView.swift`

### Do

1. Call `loadMoreVideos()` from **scroll geometry** in `onScrollGeometryChange` when:
   - `hasMore` and `nextPageUrl` are set and not loading more
   - User has scrolled: `offsetY >= max(120pt, 20% of hero height)`
   - Near bottom: `contentHeight - offsetY - containerHeight < 360pt`
2. Rely on `CategoryDetailViewModel` / `canLoadMore()` to dedupe concurrent loads.

### Do not

| Anti-pattern | Why |
|--------------|-----|
| `onAppear` on every grid cell in a plain `VStack` | All cells appear on open → instant prefetch |
| Bottom sentinel `onAppear` inside non-lazy `VStack` | Same: fires on first layout |
| `onScrollGeometryChange` with only “near bottom” | Initial layout often looks near bottom → eager load |
| `LazyVGrid` inside `ScrollView` for pagination | Lazy behavior breaks; bottom `onAppear` skipped |
| `LazyVStack` inside `ScrollView` for pagination | Still measures full height; does not fix eager load |

Search uses `LazyVStack` at the **root** of its scroll content; category detail uses a **hero + widgets + grid** inside one `ScrollView` — copy Search’s sentinel pattern only if the scroll container structure matches.

---

## Android: when to load the next page

**File:** `apps/androidMobileApp/.../categorydetail/CategoryDetailScreen.kt`

### Do

- Use `snapshotFlow { scrollState.value to scrollState.maxValue }` and call `loadMoreVideos()` when:
  - `nextPageUrl` is set, not `isLoading` / `isLoadingMore`
  - `offset >= 120.dp` (user has scrolled)
  - `maxScroll - offset <= 360.dp` (near bottom)

### Do not

- `LaunchedEffect(video.id) { onItemAppeared(index) }` on every row in a `verticalScroll` + `Column` — every row composes on open and prefetches immediately.

---

## Debugging checklist

1. **Network (first page):** Confirm `meta.videos_next_url` (or `next_url`) in the category JSON. If absent, pagination will not start.
2. **State:** After load, `CategoryDetailState.nextPageUrl` should be non-null (normalized, no `/api-v2/` prefix).
3. **Premature load:** On open, there should be **no** second request to `/video-contents?offset=…` until you scroll down.
4. **Scroll load:** Near the bottom, one request per page; `isLoadingMore` true then false; `videos` count increases.
5. **Follow-up pages:** Next responses should use `meta.next_url`; mapper `toDomainForNextPage()` unchanged.

---

## Changing pagination elsewhere

| Screen | Scroll structure | Safe trigger |
|--------|------------------|--------------|
| Home widgets | `LazyVStack` | `onItemAppeared` + prefetch threshold (see PREFETCH_PAGINATION) |
| Search results | `LazyVStack` + trailing sentinel | Sentinel `onAppear` + index prefetch |
| Category detail | `ScrollView` + hero + `VStack` grid | **Scroll position only** (this doc) |
| API video listing | `LazyVGrid` in `ScrollView` | Review separately; may need same scroll guards |

Before reusing category patterns on another screen, match **scroll container** and **meta field names** to that API.

---

## Key files

| Layer | Path |
|-------|------|
| Meta | `core/models/.../response/Meta.kt` |
| Mapper | `features/categoryDetail/.../CategoryDetailMapper.kt` |
| State / VM | `features/categoryDetail/.../CategoryDetailState.kt`, `CategoryDetailViewModel.kt` |
| iOS UI | `apps/iosApp/.../CategoryDetail/CategoryDetailView.swift` |
| Android UI | `apps/androidMobileApp/.../categorydetail/CategoryDetailScreen.kt` |
| Legacy reference | Filmnet Old `MetaResponseModel.kt`, `DataProviderUtils.makeCategoryDetailReady`, `CategoryDetailViewModel.getVideoDetailLoadMore` |

---

## History

- **02861b6** — iOS grid layout + scroll proximity (partial; still had eager load).
- **8b51243** — `videos_next_url` via `@JsonNames`, legacy widget `api_url` routing, scroll-gated load more on iOS/Android.
