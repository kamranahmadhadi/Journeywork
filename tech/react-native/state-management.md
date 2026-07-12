# State Management (React Native)

> **React Native supplement** to `skills/state-management/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native, React 19.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Server state → TanStack Query** (see data-fetching.md). This removes 80% of what people used to
  put in Redux. Decide this split first.
- **Client state → Zustand** by default (small API, no providers, selector-based subscriptions).
  **Redux Toolkit** is the justified alternative for large teams wanting strict action discipline
  and devtools time-travel. Jotai fits atom-shaped state. Pick one, write it in
  docs/architecture.md.
- **Ephemeral state** → `useState`/`useReducer` in the component.

## Standards

- One store slice per concern; expose **selectors** — components subscribe to the narrowest slice
  (`useStore(s => s.user.name)`), which is what prevents re-render storms in RN.
- Immutable updates (Zustand `set` with spreads or immer; RTK has immer built in).
- Events in (store actions), state out (selectors) — no two-way binding, no derived state stored.
- React 19: don't reach for `useMemo`/`useCallback` reflexively where the compiler handles it, but
  stable selector functions still matter for store subscriptions.

## Persistence

- Persist client state with the store's persist middleware over an **MMKV** storage adapter
  (`react-native-mmkv` — synchronous, fast), not AsyncStorage.
- Always set a `version` + `migrate` function in persist config — unversioned persisted state is a
  crash on upgrade.
- Tokens/PII never go through store persistence — secure storage only (see authentication.md).

## Anti-patterns

- Server responses copied into Zustand/Redux "so they're global" — that's TanStack Query's cache's job.
- Subscribing to a whole store object (`useStore()` bare) in list items.
- Persisting the entire store blindly, including flags that should reset per launch.
