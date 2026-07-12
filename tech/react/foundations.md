# Project Foundations (React, web)

> **React (web) supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill
> first; this file holds React-specific stack choices, APIs, and gotchas.
> **Baseline: current stable React** + React Compiler, TypeScript, Node LTS.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## What the current baseline means

- **React 19 core**: Actions (`useActionState`, `useOptimistic`, form `action` props), `use()`,
  ref-as-prop (no `forwardRef` needed), ref cleanup functions, document metadata hoisting.
- **19.2 additions**: `<Activity />` (hide UI while preserving state — tabs, back-stacks),
  `useEffectEvent` (non-reactive logic out of effect deps), Performance Tracks in DevTools
  profiling, SSR suspense-boundary batching and partial pre-rendering APIs.
- **React Compiler 1.0 is stable** — it auto-memoizes; new projects should enable it (babel/swc
  plugin) and stop hand-writing `useMemo`/`useCallback`/`memo` as a routine.
  `eslint-plugin-react-hooks` v6 ships the compiler diagnostics — adopt the lint rules even before
  the compiler itself.

## Initialize (CRA is dead — deprecated 2025; never scaffold with it)

Pick by rendering needs, record the choice in docs/architecture.md:

- **Vite + React** — client-rendered SPA (internal tools, dashboards, apps behind login).
- **Next.js (App Router)** — SSR/RSC, SEO-relevant or content-heavy products; server components +
  server actions are the data path.
- **React Router (framework mode) or TanStack Start** — full-stack React with loaders/actions,
  lighter-weight than Next.
- TypeScript `strict: true` from day one in all cases.

## Version management

- One `package.json` + lockfile; pin the toolchain in `engines` and CI's Node to the same LTS.
- The compatibility set that moves together: React ↔ react-dom ↔ @types/react ↔ your
  framework/router major ↔ eslint-plugin-react-hooks. Type errors after a React bump are usually a
  stale `@types/react`.

## Environment & config

- Vite: `import.meta.env.VITE_*`; Next: `NEXT_PUBLIC_*` — both are **public, bundled into client
  JS**. Server-only env vars (no prefix, read in server code) are the only place for secrets.
- Commit `.env.example`; never `.env`.

## Checklist

- [ ] Framework chosen deliberately; CRA nowhere in sight
- [ ] TS strict; compiler (or at least its ESLint rules) enabled
- [ ] React/types/framework versions aligned
- [ ] Secrets only in server-side env; `.env.example` committed
