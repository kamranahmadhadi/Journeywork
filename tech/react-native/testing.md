# Testing (React Native)

> **React Native supplement** to `skills/testing/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pyramid

- **Unit**: pure domain/`core/` code in plain **Jest** (no RN preset needed if imports are clean —
  which is the point of keeping domain pure).
- **Integration/component**: **Jest** (`react-native` preset or `jest-expo`) + **React Native
  Testing Library** (RNTL). Query by `getByRole`/`getByLabelText`/`getByText`; interact with
  `userEvent` (not bare `fireEvent` — userEvent models real event sequences).
- **E2E**: **Maestro** (YAML flows, low flake, the default choice) or **Detox** (gray-box, deeper
  control) on real release-ish builds of critical paths only.

## Mock at the boundary

- **Network**: **MSW** (Metro/Node interop works with its server API in Jest) or `nock` — mock
  HTTP, not your repositories/hooks.
- **Native modules**: `jest.mock('react-native-mmkv')` etc. at the module boundary; most
  well-maintained libraries ship official Jest mocks (Reanimated: `react-native-reanimated/mock`;
  gesture-handler ships `jestSetup`). Register them once in `jest.setup.ts`, not per test file.
- TanStack Query in tests: fresh `QueryClient` per test with `retry: false` — retries make failing
  tests take 30s and pass flakily.

## Determinism

- `jest.useFakeTimers()` for debounce/animation-adjacent logic; advance explicitly.
- Inject clocks/randomness seams in domain code (see skills/domain-core) — never `Date.now()`
  inside a rule.
- Async UI assertions via RNTL's `findBy*`/`waitFor` — never arbitrary `setTimeout` sleeps.

## Running

- `npx tsc --noEmit && npx eslint . && npx jest` is the local + CI check trio; document it in
  CLAUDE.md. E2E runs on CI against a built binary (EAS Build artifact or local release build).

## Anti-patterns

- `getByTestId` as the default query (skips the a11y tree RNTL is designed to exercise).
- Snapshot tests of whole screens (brittle, review-blind).
- E2E suites covering everything (slow, flaky) instead of the critical paths.
