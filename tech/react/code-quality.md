# Code Quality (React, web)

> **React (web) supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first.
> Baseline: current stable React, TypeScript, ESLint 9 flat config.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **TypeScript strict** (`strict: true`, plus `noUncheckedIndexedAccess` for new code). Vite/esbuild
  don't type-check — **`tsc --noEmit` must be in the check command** or type errors ship.
- **ESLint 9 (flat config)**: `typescript-eslint` + **`eslint-plugin-react-hooks` v6** — flat-config
  default, and its compiler-powered rules are the Rules-of-React enforcement that makes the React
  Compiler effective; `exhaustive-deps` is a bug detector — fix the dependency (or use 19.2's
  `useEffectEvent` when "latest value without re-firing" is genuinely what you mean), don't
  disable the line. Add `eslint-plugin-jsx-a11y` (pairs with accessibility.md).
- **Prettier** separate from ESLint. (**Biome** is a legitimate all-in-one alternative — but it
  can't run the react-hooks/compiler rules, so keep ESLint for those even under Biome.)
- **Pre-commit**: lefthook/husky + lint-staged (Prettier + ESLint on staged files); `tsc` and tests
  belong in CI/pre-push, not pre-commit.
- **Conventional Commits.**

## The check command

```
npx tsc --noEmit && npx eslint . && npx vitest run && npm run build
```

Document in CLAUDE.md; CI runs exactly this (the production build catches what jsdom can't).

## Standards (React-flavored)

- No `any`, no `as unknown as X` laundering, no `@ts-expect-error` without a why-comment. API
  types are zod-inferred (see networking-api.md), not hand-written interfaces that drift.
- Discriminated unions + exhaustive `switch` with an `assertNever` default for closed types.
- Components stay pure and compiler-legible (no mutation during render, hooks at top level) — the
  hooks lint enforces this; violations mean the compiler silently skips the file.
- Named exports over default exports (refactor-safe, consistent imports); no barrel-file re-export
  trees (see architecture-patterns.md).

## Anti-patterns

- Trusting Vite/CI builds to catch type errors (they transpile, they don't check).
- `// eslint-disable-next-line react-hooks/exhaustive-deps` as a reflex.
- ESLint configured to run Prettier's job (slow lint, noisy diffs).
