# Data Fetching (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Repository as single source of truth (offline-first)

The UI observes a `Flow<T>` from **Room** — never the network directly. The network's job is to **refresh the database**; Room is the source of truth the UI renders. This gives you offline reads, instant cache hits, and one code path for cached + fresh data:

```kotlin
override fun observeArticles(): Flow<List<Article>> =
    dao.observeArticles().map { it.map(ArticleEntity::toDomain) }

override suspend fun refresh() {
    val fresh = api.getArticles()          // network I/O
    dao.upsertAll(fresh.map(ArticleDto::toEntity))  // write-through; Flow re-emits
}
```

`observe*` returns the cached Flow immediately; `refresh()` is a separate suspend call the ViewModel triggers (on open, pull-to-refresh, or WorkManager). The Room `Flow` emits automatically after the write — no manual re-query. Collect it in the Fragment/Activity via `repeatOnLifecycle(STARTED)`.

## Map to a sealed UiState (why: exhaustive UI states)

Fold data + loading + error into a sealed result the UI renders with a `when` — no nullable-field guessing:

```kotlin
sealed interface FeedUiState {
    data object Loading : FeedUiState
    data class Success(val items: List<Article>) : FeedUiState
    data class Error(val message: String) : FeedUiState
}
```

Catch network/DB failures in the repository or ViewModel (`runCatching` / `.catch { }` on the Flow) and map to `Error` — surface a message, keep showing cached data where possible, offer retry.

## Paging 3 for large/endless lists

Use **`androidx.paging:paging-runtime`** for feeds you can't load whole. `Pager(PagingConfig)` + a `PagingSource` for network-only; add a **`RemoteMediator`** for the offline-first case where Room is the source of truth and the network backfills pages. Keep the `Pager` in the repository/ViewModel, not the UI. Render `PagingData` through a **`PagingDataAdapter`** on a `RecyclerView`:

- Collect the flow in `repeatOnLifecycle(STARTED)` and hand each page to the adapter with `adapter.submitData(lifecycle, pagingData)` (or `submitData(pagingData)` from inside a coroutine).
- Wire load/error/retry UI with a **`LoadStateAdapter`** for the header and/or footer (`adapter.withLoadStateHeaderAndFooter(...)`), and observe `adapter.loadStateFlow` for the initial refresh spinner / empty state / retry button.
- Supply a **`DiffUtil.ItemCallback`** to the `PagingDataAdapter` so item diffing and animations are correct.

## Background sync & staleness

- **WorkManager** for deferrable, guaranteed sync (`PeriodicWorkRequest` with `Constraints` like `NetworkType.CONNECTED`); use a `HiltWorker` + `@HiltWorkerFactory` for injection. Not for immediate in-screen fetches — that's a `viewModelScope` suspend call.
- **Staleness/invalidation**: store a `lastFetched` timestamp per resource; skip the network if fresh, refetch if stale. On explicit refresh, upsert (don't clear-then-insert — that flashes an empty list). Deletions must be reconciled (tombstones or replace-by-key), or removed rows linger in the cache.

## Anti-patterns

- ViewModel/UI collecting Retrofit calls directly, bypassing Room and losing offline support.
- Two sources of truth: caching network results in a `StateFlow` *and* in Room, which drift.
- `clearAll()` + `insertAll()` on refresh — causes an empty-list flash and loses in-flight reads.
- Manual endless-scroll paging (`OnScrollListener` offset counters, dedup) where Paging 3 + `RemoteMediator` fits.
- WorkManager for user-visible immediate fetches; blocking refresh on the main thread.
- Ignoring server-side deletions so stale rows persist in the local cache forever.

## Checklist

- [ ] UI observes a `Flow` from Room; network writes through to the DB (Room is the SoT)
- [ ] Results mapped to a sealed `UiState`/`Result`; errors surfaced with retry, cache preserved
- [ ] Large lists use Paging 3 via `PagingDataAdapter`/`RecyclerView` + `LoadStateAdapter` (`RemoteMediator` when offline-first)
- [ ] Background sync via WorkManager with constraints; staleness/invalidation handled
