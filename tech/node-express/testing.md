# Testing (Node.js + Express backend)

> **Node/Express supplement** to `skills/testing/SKILL.md`. Read the generic skill first.
> Baseline: Vitest (or node:test), supertest, Testcontainers.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pyramid (backend-flavored)

- **Unit**: services and `domain/` functions with injected fake repositories — plain Vitest, no
  HTTP, no DB. This is where business-rule coverage lives.
- **Integration (the backbone for APIs)**: **supertest against the app** — `request(app)` imports
  `app.ts` directly (no `listen()`, no port; the app/server split in architecture-patterns.md
  exists for this). Assert status + response envelope + side effects.
- **Real infrastructure via Testcontainers**: `@testcontainers/mongodb` (plus `/kafka`, `/redis`
  for whichever the project uses) spins up throwaway containers per suite — repository and
  consumer tests run against the real dependency, not mocks of it. (`mongodb-memory-server` is a
  lighter Mongo-only alternative.) Mock the external boundary you don't own (third-party HTTP via
  **msw**/nock) — never your own repositories in integration tests.
- **E2E**: a handful of critical flows against `docker compose up` — auth, the money path,
  one produce→consume round trip.

## What to cover for every endpoint

The happy path, each validation failure (zod rejects → 400 envelope), authn (401) and authz (403),
not-found (404), and the error envelope shape on a forced 500 (no stack trace leaking — this is a
test, not a hope).

## Determinism

- `vi.useFakeTimers()` + `vi.setSystemTime()` for TTL/expiry logic; injected clock in `domain/`.
- Isolation: unique DB name (or truncation) per test file; unique cache-key prefix (if a cache is used); fresh consumer
  group ids in Kafka tests — parallel test files must not share state.
- Kafka consumer tests: produce a message, await the handler's observable side effect with a
  bounded poll — never `sleep(2000)` and hope.

## Running

`npx tsc --noEmit && npx eslint . && npx vitest run` locally and in CI (Testcontainers needs a
Docker-capable runner). Document in CLAUDE.md.

## Anti-patterns

- Mocking Mongoose/the Mongo driver (tests pass, queries broken — Testcontainers exists).
- Binding a real port per test file instead of supertest-on-app (port collisions, slow).
- Shared fixture state making test order matter.
- Testing controllers by calling them with hand-built `req`/`res` fakes (supertest exercises the
  real middleware chain).
