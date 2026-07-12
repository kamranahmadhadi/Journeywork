---
name: testing
description: Testing strategy for any app — a unit/integration/E2E pyramid, deterministic tests, and mocking only the external boundary. Use when adding tests, setting up test infra, or verifying behavior before release. Consult whenever code changes need verification.
---

# Testing

## Pyramid

- **Unit**: pure functions, use cases, and domain rules with the stack's standard unit framework —
  fast, no rendering, no I/O.
- **Integration**: state holders and repositories with the async-testing utilities the stack
  provides (controlled schedulers/clocks, stream assertion helpers). UI components with the
  framework's component/UI test runner, asserting on accessible semantics.
- **E2E**: critical user journeys only, with the ecosystem's E2E tool (Maestro, Playwright,
  Detox, …) on real builds.

## Standards (why: tests that don't break on refactor)

- Query UI by **role/text/accessible label**, not by test IDs (use a test ID only as a last resort).
- Test behavior and edge states: loading, error, empty, success — not implementation details.
- Mock the **external boundary** (network client, platform services), not your own modules.
- Make tests deterministic: inject clocks/schedulers and any randomness seam; no real time, no real
  animation timing, no real network.

## Running

Document the exact commands per test level in CLAUDE.md (unit/integration command, UI-test command,
E2E command) so no session guesses. The full suite must be runnable with one documented command —
the same one CI runs.

## Anti-patterns

- Asserting implementation details (private state, call counts of private functions).
- Snapshot-testing everything (brittle, low signal).
- Flaky tests gated on real timers/animations/network.

## Checklist

- [ ] Behavior + edge states covered at unit/integration level
- [ ] External boundary mocked; clocks/schedulers/randomness injected
- [ ] Critical paths have E2E coverage
- [ ] Suite is deterministic + green on all targets

## Stack-specific notes

Everything above applies to any stack. Before writing tests, check `tech/<stack>/testing.md` in this
same `.claude` directory (e.g. `tech/kotlin-multiplatform/testing.md`) and read it if it exists — it
holds the stack's test frameworks, run commands, and gotchas. Add new stack-specific lessons there,
not here.
