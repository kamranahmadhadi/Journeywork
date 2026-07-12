# Project Foundations (Docker — run any project in containers)

> **Docker supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first.
> **Baseline: current stable Docker Engine, Compose, BuildKit/buildx.** This is an *infrastructure*
> folder — it composes with an app-stack folder (node-express, react, …), which owns what runs
> inside the container.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Local development via Compose (the "run the project" answer)

- One **`docker-compose.yml`** at the repo root runs the app's dependencies (DB, cache, broker);
  the app itself runs on the host for fast iteration (`npm run dev` + containerized Mongo/Redis/
  Kafka) — or fully containerized with a bind-mounted source + the dev server, when host toolchains
  are the problem you're solving.
- `docker compose up -d` + the app's dev command is the whole onboarding — document exactly that
  in CLAUDE.md.
- **Profiles** separate optional services (`--profile kafka`); **healthchecks** on every service +
  `depends_on: { condition: service_healthy }` so "up" means *ready*, not just started.
- Named **volumes** for data that should survive restarts; bind mounts only for source code.
  `docker compose down -v` is the documented reset-the-world command.
- Container-to-container networking uses **service names** (`mongodb://mongo:27017`), not
  localhost; the host reaches services via published ports. Getting this backwards is the #1
  compose confusion.

## Dockerfile basics (details per concern in the other files)

- **Multi-stage always**: build stage (toolchain, dev deps) → runtime stage (minimal base, built
  artifacts only). The runtime image never contains compilers, dev dependencies, or source.
- **Pin the base image** to the app stack's LTS (`node:24-slim`, matching `engines`) — the version
  lives in one place and moves deliberately (see the app stack's foundations file).
- **`.dockerignore` is mandatory** from day one: `node_modules`, `.git`, `.env`, build output —
  without it, builds are slow and secrets leak into layers.
- Order instructions least→most volatile: dependency manifests + install first, source `COPY`
  last, so day-to-day builds hit the layer cache (see performance.md).

## Environment & config

Config via environment variables (12-factor), supplied by compose `env_file`/`environment` locally
and the orchestrator in production. **Never bake env values or secrets into the image** — an image
should run in any environment unchanged. `.env` is gitignored, `.env.example` committed (same rule
as every app stack).

## Checklist

- [ ] `docker compose up -d` + one documented command runs the project locally
- [ ] Healthchecks + `service_healthy` dependencies; volumes vs bind mounts deliberate
- [ ] Multi-stage Dockerfile, pinned base, `.dockerignore` in place
- [ ] Config from env only; image identical across environments
