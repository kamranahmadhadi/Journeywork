# State Management (React, web)

> **React (web) supplement** to `skills/state-management/SKILL.md`. Read the generic skill first.
> Baseline: current stable React + React Compiler.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Decide where state lives (in this order)

1. **Server state** → TanStack Query, or RSC/loaders in framework apps (see data-fetching.md).
2. **URL state** → the router (filters, tabs, selection — see navigation.md).
3. **Local state** → `useState`/`useReducer` in the component.
4. **Shared client state** (session UI, theme, cart) → **Zustand** by default; Redux Toolkit for
   large teams wanting action discipline; Jotai for atom-shaped graphs. Pick one, record it.
5. **Context** is for dependency injection (theme, current user, services) — low-frequency values.
   High-frequency values in context re-render every consumer; that's what the stores solve with
   selectors.

## React 19 primitives to use instead of hand-rolling

- **`useActionState` + form actions** for submit flows (pending/error/result in one place).
- **`useOptimistic`** for optimistic UI tied to an action.
- **`use(promise)`** with Suspense for reading async values in render (framework/RSC contexts).
- **`useEffectEvent`** (19.2) when an effect needs the latest props/state without re-firing —
  stops the "add it to deps and now it loops" workaround cycle.

## Standards

- Store subscriptions via **selectors** (`useStore(s => s.slice)`); immutable updates.
- **React Compiler changes the defaults**: don't litter `useMemo`/`useCallback`/`memo` — write
  plain code, keep components pure, follow the Rules of React (hooks lint v6 enforces
  compiler-compatibility), and let the compiler memoize.
- Derive, don't store: computed values are computed in render (cheap by default under the
  compiler), not mirrored into state. Syncing state with `useEffect` is almost always a design smell.

## Persistence

Zustand persist middleware over `localStorage` with a `version` + `migrate` — and never for
tokens/PII (see authentication.md: httpOnly cookies, not JS-readable storage).

## Anti-patterns

- Server responses copied into a store (two caches, one stale).
- One giant context re-rendering the app on every keystroke.
- `useEffect`-chains syncing derived state that a plain expression computes.
