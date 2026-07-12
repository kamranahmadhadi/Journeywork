# Testing (Docker in the test loop)

> **Docker supplement** to `skills/testing/SKILL.md`. Read the generic skill first.
> Baseline: current stable Docker Engine, Testcontainers.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Real dependencies via Testcontainers

The generic rule "mock the external boundary, not your own modules" has a corollary: your database
isn't an external boundary — run the real one. **Testcontainers** gives each test suite a
throwaway container (Mongo, Redis, Kafka, Postgres) with a random port, started in code and
destroyed after — no shared state, no "is the local DB running" flake, parallel-safe.

- Prefer Testcontainers (per-suite, in-code) over a long-lived compose stack for integration
  tests; use the compose stack for E2E and manual dev.
- CI needs a Docker-capable runner (or Testcontainers Cloud); ensure image pulls are cached
  (registry mirror / pre-pull in the runner image) or startup time dominates the suite.

## Testing the image itself (not just the app)

The Dockerfile is code; give it a smoke test in CI after the build:

- `docker run --rm app:sha` boots, `/healthz` responds, and the process **exits cleanly on
  SIGTERM within the timeout** (this single check catches broken signal handling — the top cause
  of dropped requests on deploy).
- Container runs as non-root (`docker inspect` the user), expected port exposed, image size within
  budget (performance.md).
- Structure tests (container-structure-test) or a short script — either way it runs on every PR
  that touches the Dockerfile.

## Compose for E2E

- A dedicated `docker-compose.test.yml` (or a `test` profile) brings up the full stack; E2E runs
  against it in CI. **Healthchecks + `depends_on: condition: service_healthy`** replace every
  `sleep 10` — wait for ready, not for started.
- Seed data via an init service/script, not by hand; `docker compose down -v` between runs so E2E
  starts from a known state.

## Anti-patterns

- Mocking the DB driver in "integration" tests while a real container was one dependency away.
- `sleep`-based readiness waits (flaky slow) instead of healthcheck conditions.
- A shared, long-lived "test database" container that makes test order matter.
- Never testing SIGTERM behavior, then discovering it during the first real deploy.
