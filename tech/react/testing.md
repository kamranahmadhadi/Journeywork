# Testing (React, web)

> **React (web) supplement** to `skills/testing/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pyramid

- **Unit**: pure `domain/`/`core/` code in **Vitest** — no DOM, no React, fastest feedback.
- **Component/integration**: **Vitest + React Testing Library + user-event** in jsdom (Vitest
  **browser mode** with Playwright provider when jsdom's fidelity gaps bite — real layout, real
  events).
- **E2E**: **Playwright** on critical paths against a real build — auth flow, checkout, the
  money paths. Not everything.

## Mock at the boundary

- **Network: MSW** — one set of request handlers mocks the API for component tests, Storybook, and
  local dev alike; components/hooks/queries run unmocked. Don't mock your own hooks or fetch
  wrappers — that tests the mock.
- TanStack Query: fresh `QueryClient` per test, `retry: false` (retries turn one failure into a
  slow flaky pass).
- Time/randomness: `vi.useFakeTimers()` + `vi.setSystemTime()`; seams injected in domain code.

## Standards

- Query by role/label (`getByRole('button', { name: /save/i })`) — doubles as an a11y gate;
  `getByTestId` is the last resort.
- `await user.click(...)` (user-event) over `fireEvent` — real event sequences, and it surfaces
  "button was disabled" bugs `fireEvent` walks past.
- Async assertions with `findBy*`/`waitFor` — never fixed sleeps.
- RSC/server-action-heavy apps: server components don't render in jsdom — test their *logic* as
  extracted pure functions, their *rendering* in Playwright against the framework's dev/build
  server, and client islands in RTL as usual.

## Running

`npx tsc --noEmit && npx eslint . && npx vitest run` locally and in CI, plus `playwright test` on
CI against a production build. Document in CLAUDE.md.

## Anti-patterns

- Snapshot tests of whole trees (review-blind, churn on every style change).
- Testing implementation details (hook internals, state shapes) instead of rendered behavior.
- An E2E suite so broad and flaky that red means "re-run" instead of "broken".
