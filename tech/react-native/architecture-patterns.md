# Architecture Patterns (React Native)

> **React Native supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill
> first. Baseline: current stable React Native, New Architecture.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Feature-first layout

```
app/          Expo Router file-based routes (or src/navigation/ with React Navigation)
src/
  ui/         design system: theme, tokens, shared presentational components
  feature/    <feature>/{ui, state, domain, data}
  core/       result/error types, zod schemas, pure utils (no react/react-native imports)
  data/       API client, repositories/query hooks, storage
  domain/     shared models + pure business logic
  di/         composition — providers, store wiring
```

With Expo Router, files under `app/` are **routes only** — thin wrappers that import the real
screen from `src/feature/<name>/ui/`. Don't let business logic accumulate in route files.

## Boundary rules

- `domain/` and `core/` import neither `react` nor `react-native` — plain TS, testable in plain
  Jest with no test renderer.
- Features don't import each other's internals; share via `ui/`, `core/`, `domain/`, `data/`.
- No business logic in components — orchestration in hooks/stores, rules in pure domain functions.

## Platform-specific code

- JS-level divergence: file suffixes — `Thing.ios.tsx` / `Thing.android.tsx` (+ `.native.tsx` /
  `.web.tsx` if web is a target). Metro picks the right one; keep each a thin implementation of one
  shared interface + shared types file (`Thing.d.ts` or a `Thing.shared.ts`).
- Small inline forks: `Platform.select({ ios, android })` — fine for a value, not for behavior.
- Native-level divergence: a Turbo/Expo module behind an interface (see platform-interop.md).

## Anti-patterns

- Route files (Expo Router `app/`) containing state, fetching, or rules.
- `Platform.OS === 'ios'` branches scattered through features instead of one suffixed file.
- Importing react-native types into `domain/` (kills plain-Jest testability and future portability).
