# Performance (React, web)

> **React (web) supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current stable React + React Compiler.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Measure first

- **React DevTools Profiler** with 19.2's **Performance Tracks** (React renders show up on the
  Chrome Performance timeline) — find *what* re-renders and *why* before touching code.
- **Core Web Vitals** are the product metrics: LCP, INP, CLS — measured in the field (`web-vitals`
  → your telemetry), not just Lighthouse on a dev machine. Lab: Lighthouse/Chrome tracing on a
  **production build with CPU/network throttling**.
- Bundle: `vite-bundle-visualizer` / `@next/bundle-analyzer` + a CI **size budget** (size-limit) so
  regressions fail PRs instead of accreting.

## Common fixes

- **Re-renders**: the **React Compiler** does the memoization — your job is compiler-legible code:
  pure components, Rules of React, state colocated where it changes. Delete stale hand-`memo`
  clutter as you touch files; verify wins in the Profiler.
- **Bundle**: per-route code splitting (framework default — don't defeat it with barrel imports);
  `React.lazy` heavy below-the-fold widgets; check heavyweight deps for lighter equivalents before
  optimizing render code.
- **Long lists**: virtualize past a few hundred rows — TanStack Virtual; stable keys always.
- **INP / main thread**: break up long tasks (`useTransition` for non-urgent updates,
  `useDeferredValue` for expensive derived UI); move genuinely heavy computation to a Web Worker
  (see platform-interop.md).
- **LCP/CLS**: dimensions on images (`width`/`height`), `loading="lazy"` below the fold,
  `fetchpriority="high"` on the hero, `font-display: swap` + preloaded fonts.
- **19.2 tools**: `<Activity />` keeps hidden-tab state without visible cost; SSR apps get
  suspense-boundary batching and partial pre-rendering.

## Anti-patterns

- Profiling dev builds (StrictMode double-render + no compiler output = ghost problems).
- Hand-sprinkled `useMemo`/`useCallback` "optimization" passes under the compiler.
- A 2MB "shared" chunk because everything imports from one barrel `index.ts`.
- Chasing micro-renders while a 400KB dependency dominates LCP.
