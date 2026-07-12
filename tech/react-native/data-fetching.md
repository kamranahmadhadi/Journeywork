# Data Fetching (React Native)

> **React Native supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

**TanStack Query v5** owns server state: caching, deduplication, invalidation, retries. Query hooks
live in `data/` per domain (`useProfile`, `useUpdateProfile`) wrapping the one API client (see
networking-api.md). Components never call the client directly.

## RN-specific wiring (the part web guides skip)

- **Online status**: wire `onlineManager` to `@react-native-community/netinfo` so queries pause
  offline and refetch on reconnect.
- **App focus**: wire `focusManager` to `AppState` — "refetch on window focus" means
  background→foreground on mobile.
- **Screen focus**: with React Navigation, refetch-on-focus per screen needs `useFocusEffect`
  (or the community `useRefreshOnFocus` pattern) — navigators keep unfocused screens mounted, so
  they don't refire queries by default.

## Standards

- `staleTime` is a deliberate per-query decision, not the default zero everywhere.
- Mutations invalidate (or `setQueryData`-update) the affected queries; optimistic updates use
  `onMutate` snapshot + `onError` rollback.
- Pagination via `useInfiniteQuery` with typed page params, feeding a virtualized list.
- Retries: idempotent reads only; cap with backoff; never retry 4xx.

## Offline-first (when the product needs it)

- Persist the cache with `persistQueryClient` + an MMKV persister for instant cold-start data.
- Queue writes offline: mutation defaults + `resumePausedMutations` on reconnect; make server
  endpoints idempotent.

## Anti-patterns

- `useEffect` + `fetch` + `useState` hand-rolled fetching (no dedupe, no cache, no retry).
- Copying query results into a store (two sources of truth).
- Infinite refetch loops from unstable query keys (inline objects/arrays — memoize or serialize).
