# Architecture Patterns (React, web)

> **React (web) supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill
> first. Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Feature-first layout

```
src/
  app/        entry, providers, router config (or Next app/ / routes/ dir — routes stay thin)
  ui/         design system: tokens, shared presentational components
  feature/    <feature>/{ui, state, domain, data}
  core/       result/error types, zod schemas, pure utils (no react imports)
  data/       API client, query hooks/repositories, storage
  domain/     shared models + pure business logic
```

Route files (Next `app/`, React Router `routes/`) are **wiring only** — they compose screens from
`feature/`; data loading goes through loaders/server components that call `data/`.

## Server/client boundary (RSC frameworks)

- Default to **server components**; add `'use client'` only where interactivity requires it, and
  push the directive to the **leaves** — a `'use client'` high in the tree drags everything below
  it into the client bundle.
- Server-only code (DB clients, secrets) gets `import 'server-only'` so a client import fails at
  build time instead of leaking.
- Serialization boundary: props crossing server→client must be serializable — pass plain data, not
  class instances or functions (server actions are the exception).

## Boundary rules

- `domain/` and `core/` import no React — plain TS, testable without a DOM.
- Features don't import each other's internals; share via `ui/`, `core/`, `domain/`, `data/`.
- Components render; hooks orchestrate; domain functions decide. A 400-line component that
  fetches, transforms, and renders is three modules pretending to be one.

## Anti-patterns

- `'use client'` at the layout/page level "to make errors go away".
- Business rules living inside components or route loaders instead of `domain/`.
- A `utils/` dumping ground; barrel files (`index.ts` re-exporting a whole tree) that wreck
  tree-shaking and create circular imports.
