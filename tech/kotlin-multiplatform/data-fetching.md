
# Data Fetching (Repository + Coroutines/Flow)

> **Kotlin Multiplatform (Compose) supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Core idea

There is no TanStack-Query equivalent — the **repository** owns server state: fetching, caching,
invalidation, retries. ViewModels call the repository and expose results as `UiState`; composables
subscribe. Repositories return `Flow` (streams) or `suspend` functions returning a typed `Result`.

## Standards

- One repository per domain; it is the only thing that calls the Ktor client (see networking-api).
- Expose reads as `Flow` so the UI updates reactively; writes as `suspend` returning a `sealed Result`.
- Cache deliberately: in-memory (`StateFlow`/cache map) + persistent (SQLDelight) as needed. For SWR/dedupe/cache like TanStack, consider **Store5** (`Store`/`MutableStore`).
- Mutations update or invalidate the affected cached streams; use optimistic updates with rollback on failure where UX warrants.
- Run on an **injected** dispatcher; never block the main thread.

## Offline-first (mobile matters)

- Observe connectivity via `expect`/`actual` and pause/resume or fall back to cache.
- Persist the cache (SQLDelight / settings) for instant cold-start data where appropriate.
- Queue writes while offline; flush on reconnect (idempotently).

## States

Every consuming screen handles loading, error, and empty explicitly — never assume data exists.

## Anti-patterns

- Calling the Ktor client directly from a ViewModel/composable instead of through a repository.
- Parking server data permanently in `UiState` instead of letting the repository own/refresh it.
- Retrying non-idempotent or 4xx requests.

## Checklist

- [ ] Repository owns server state; UI subscribes
- [ ] Reads as Flow, writes return a typed Result; invalidation handled
- [ ] Offline + reconnect handled (cache + queued writes)
- [ ] Loading/error/empty states present
