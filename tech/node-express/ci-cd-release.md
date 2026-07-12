# CI/CD & Release (Node.js + Express backend)

> **Node/Express supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first.
> Baseline: current Node LTS, Docker, MongoDB (+ whatever optional dependencies the project runs).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pipeline shape

- **On PR**: `tsc --noEmit`, ESLint, Vitest (unit + supertest integration; Testcontainers needs a
  Docker-capable runner), then **build the production Docker image** — the image build catches
  what jsdom-free unit tests can't.
- **On main/tag**: build the image **once**, tag with the git SHA, push to the registry, promote
  that same image through staging → production. Runtime config comes from the environment, never
  baked in.

## Dockerfile (the Node-specific bits)

Multi-stage: build stage (`npm ci`, `tsc`) → runtime stage (`node:24-slim`, `npm ci --omit=dev`,
compiled `dist/` only). Run as the **non-root** `node` user. `.dockerignore` excludes
`node_modules`, `.env`, `.git`. Pin the base image major to the LTS in `engines`.

## The three production behaviors every deploy relies on

1. **Health endpoints, split**: `/healthz` (liveness — process up) vs `/readyz` (readiness — one
   ping per dependency the project actually uses: Mongo, Kafka, Redis, …). Readiness failing takes
   the instance out of the LB without killing it; conflating the two causes restart loops during a
   dependency blip.
2. **Graceful shutdown on SIGTERM**, in order: stop accepting (server.close), notify sockets
   (io.close — realtime-sockets.md), disconnect Kafka consumer (commits offsets —
   messaging-queues.md), drain in-flight requests, close datastore connections, exit. Bound it
   with a timeout (~10s) then force-exit. Without this, every deploy drops requests and replays
   messages.
3. **Migrations as a deploy step** (`migrate-mongo up`) *before* the new version takes traffic —
   run once (init container/release phase), not on every instance's boot. Migrations are
   backward-compatible with the previous app version (deploys overlap).

## Versioning & observability

Semver + git tag; inject the SHA as `APP_VERSION` at build — expose it in `/healthz` and attach it
to logs/errors so "which version broke" is never a question. Structured pino logs to stdout
(the platform ships them); alert on error rate, p95 latency, event-loop delay, consumer lag.

## Anti-patterns

- `npm install` (not `ci`) in CI; dev dependencies in the runtime image; running as root.
- One `/health` endpoint that checks everything (restart storm when any dependency blips).
- Killing the process on deploy with no SIGTERM handling (dropped requests, duplicate Kafka work).
- Migrations run manually "when we remember", or auto-run by every booting replica.
