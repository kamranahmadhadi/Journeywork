# Legacy Onboarding & Upgrades (React, web)

> **React (web) supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The compatibility matrix

React ↔ react-dom ↔ **@types/react** ↔ framework/router major ↔ testing library ↔
eslint-plugin-react-hooks. The types package and the framework are what actually break during React
bumps — audit them first. Ecosystem libs (query, forms, UI kits) declare React peer ranges; `npm ls
react` finds the duplicates that cause "invalid hook call" mysteries.

## Audit points specific to legacy React

- **Build tool**: **CRA is dead** (deprecated 2025, no React 19 support) — a CRA codebase migrates
  to **Vite** (SPA) or a framework first; that unblocks everything else. Webpack-custom setups:
  price a Vite migration against maintaining the config.
- **React version + patterns**: class components (work fine, don't rewrite for sport — but no new
  ones), legacy context, `ReactDOM.render` (React 18's `createRoot` is the first gate),
  `UNSAFE_` lifecycles, string refs, `findDOMNode` — all removal work before/at 19.
- **19 removals to check**: `propTypes`/`defaultProps` on functions (dead — TS + default params),
  `forwardRef` (works but obsolete — ref is a prop), legacy act imports, UMD builds.
- **State era**: Redux-everything codebases usually want server state peeled off into TanStack
  Query first — it deletes more code than any refactor.
- StrictMode on? If not, that's the first PR after green builds — it surfaces the effect bugs the
  19 upgrade will otherwise surface in production.

## Upgrade sequencing

1. Green build + tests + StrictMode clean (generic skill: stabilize first).
2. Escape CRA/legacy bundler → Vite; no behavior changes in the same PR.
3. Walk majors in order **17 → 18 (createRoot, automatic batching) → 19 → 19.2**, using each
   codemod set (`npx codemod react/19/...`, types codemods). One major per PR; run the suite and
   the app between steps.
4. Adopt **eslint-plugin-react-hooks v6** with compiler rules and fix violations — that *is* the
   React Compiler readiness audit. Then enable the compiler and delete hand-memoization
   incrementally (it's per-file safe; adopt dir-by-dir).

## Anti-patterns

- Rewriting class components wholesale as the "upgrade" (churn, no user value).
- Jumping 16→19 in one PR because "it compiles".
- Enabling the compiler on a codebase that fails Rules-of-React lint (silent bail-outs — you get
  nothing and assume you got everything).
- Following pre-2025 guides to CRA or `forwardRef`-everywhere.
