# Code Quality (React Native)

> **React Native supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native, TypeScript.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **TypeScript strict**: extend `@react-native/typescript-config` (bare) or Expo's base tsconfig;
  `strict: true` non-negotiable. `npx tsc --noEmit` is part of the check command — Metro does not
  type-check; without this step type errors ship.
- **ESLint** (flat config): `@react-native/eslint-config` or `eslint-config-expo`, plus:
  - `eslint-plugin-react-hooks` — `exhaustive-deps` is a bug detector, not a style rule; fix the
    dependency, don't disable the line.
  - `eslint-plugin-react-native` — `no-inline-styles`, `no-unused-styles`, `no-raw-text` (pairs
    with the AppText-only rule in ui-design-system.md).
- **Prettier** separate from ESLint (formatting is not linting).
- **Pre-commit**: lefthook (or husky) + lint-staged running Prettier + ESLint on staged files;
  keep it fast, leave `tsc` and Jest to CI/pre-push.
- **Conventional Commits.**

## The check command

```
npx tsc --noEmit && npx eslint . && npx jest
```

Document it in CLAUDE.md; CI runs exactly this (plus a release-mode Android assemble — see
ci-cd-release.md).

## Standards (RN-flavored)

- No `any`, no `as unknown as X` laundering, no `@ts-expect-error` without a comment explaining
  why. Model API results as zod-inferred types (see networking-api.md) rather than hand-written
  interfaces that drift.
- Discriminated unions + exhaustive `switch` (with an `assertNever` default) for closed types —
  TS's equivalent of sealed-class exhaustiveness.
- Strip `console.*` from release with `babel-plugin-transform-remove-console` (keep `error`/`warn`
  if your crash reporter consumes them).
- Baseline legacy findings with ESLint's suppression-comment audit or a one-time `--fix` sweep;
  gate on new issues.

## Anti-patterns

- Relying on Metro/CI builds to catch type errors (they don't type-check).
- `// eslint-disable-next-line react-hooks/exhaustive-deps` as a reflex (it hides stale-closure bugs).
- ESLint running Prettier rules (slow, noisy diffs — keep them separate).
