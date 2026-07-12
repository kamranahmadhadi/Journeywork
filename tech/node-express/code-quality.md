# Code Quality (Node.js + Express backend)

> **Node/Express supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first.
> Baseline: TypeScript strict, ESLint 9 flat config, ESM.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **TypeScript strict** + `noUncheckedIndexedAccess`; `tsc --noEmit` in the check command (tsx and
  type-stripping don't type-check — same trap as bundlers).
- **ESLint 9 flat config** with `typescript-eslint` **type-checked rules on**. The two rules that
  matter most on a backend:
  - **`@typescript-eslint/no-floating-promises`** — an unawaited promise in a service is a
    swallowed error and a fire-and-forget write; on a server this is the silent-data-loss lint.
  - **`no-misused-promises`** — catches async handlers passed where sync is expected.
- **Prettier** separate (or Biome as the all-in-one — it covers this stack fine since there are no
  react-hooks rules to lose).
- **pino everywhere, `console.log` nowhere** (lint `no-console`): structured JSON logs with levels
  and redaction (security.md) — `console.log` is unstructured, synchronous-ish, and unredacted.
- Pre-commit: lint-staged (Prettier + ESLint); `tsc` + tests in CI/pre-push. **Conventional
  Commits.**

## The check command

```
npx tsc --noEmit && npx eslint . && npx vitest run
```

Document in CLAUDE.md; CI runs exactly this plus the Docker image build (ci-cd-release.md).

## Standards (backend-flavored)

- DTO types are **zod-inferred** at every boundary — HTTP input (networking-api.md), env config
  (foundations.md), Kafka events (messaging-queues.md), Mongo documents at the repository edge.
  Hand-written interfaces that "mirror" runtime shapes drift; schemas can't.
- Errors: typed `AppError` hierarchy; `throw` only `Error` subclasses (lint `only-throw-error`);
  never `catch {}` — swallowing is either handled-with-a-comment or rethrown.
- Discriminated unions + exhaustive `switch` with `assertNever` for closed types (event types,
  error codes, state machines).
- No `any`, no `as unknown as X`, no `@ts-expect-error` without a why-comment.

## Anti-patterns

- Floating promises rule disabled "because it's noisy" (it's noisy because the code drops errors).
- `console.log` debugging left in; secrets in log lines (redaction list exists — use it).
- Zod at the HTTP edge but raw `as User` casts at the Mongo edge (half a boundary is no boundary).
