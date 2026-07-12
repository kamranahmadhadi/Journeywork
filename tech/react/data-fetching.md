# Data Fetching (React, web)

> **React (web) supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Two valid paths — pick per app (foundations.md framework choice)

- **SPA (Vite)**: **TanStack Query v5** owns server state. Query hooks per domain in `data/`
  (`useProfile`, `useUpdateProfile`) wrapping the one API client; components never fetch directly.
- **RSC framework (Next/React Router framework/TanStack Start)**: **server components/loaders
  fetch; server actions mutate.** The framework's cache is the query cache; add TanStack Query on
  the client only for genuinely client-interactive data (polling, infinite scroll, live filters) —
  not as a parallel general cache.

## TanStack Query standards (SPA path)

- `staleTime` per query is a deliberate decision, not default-zero everywhere.
- Mutations invalidate or `setQueryData`-update affected queries; optimistic updates via `onMutate`
  snapshot + `onError` rollback (or `useOptimistic` when the mutation is a form action).
- `useSuspenseQuery` + Suspense/ErrorBoundary where you want declarative loading/error;
  explicit `isPending`/`isError` branches elsewhere — either way all three states render something
  intentional.
- Pagination with `useInfiniteQuery` + typed page params; stable, serialized query keys (inline
  object literals in keys = refetch loops).

## RSC-path standards

- Fetch in server components close to where data is used; React dedupes; `cache()` for per-request
  memo; tag-based revalidation (`revalidateTag`) over blunt full-route revalidation.
- Server actions validate input with zod (they are public endpoints — see security.md) and return
  typed results consumed by `useActionState`.

## Both paths

- Loading, error, and empty states are explicit per screen.
- Retries: idempotent reads only, capped with backoff; never 4xx.

## Anti-patterns

- `useEffect` + `fetch` + `useState` hand-rolled server state (dedupe/cache/retry all missing).
- Query results copied into Zustand/Redux.
- Mixing both paths for the same data (RSC fetch *and* a client query cache fighting over freshness).
