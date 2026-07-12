# Legacy Onboarding (containerizing an existing project)

> **Docker supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline: current stable Docker Engine, Compose.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Audit before containerizing (the 12-factor gap list)

Containerizing doesn't fix an app that assumes a pet server — it exposes it. Audit for:

- **Config**: values read from local files/registry instead of env vars → extract to env first
  (with a zod/validated config layer where the app stack supports it).
- **State on local disk**: file uploads, generated files, file-based sessions, SQLite → move to
  object storage / a session store / a real DB, or mount volumes as an explicit interim step.
  The container filesystem is disposable — that's the contract.
- **Logs to files** → stdout/stderr.
- **Signal handling**: does the process shut down gracefully on SIGTERM? (Usually no — see the app
  stack's ci-cd file; without it every restart drops work.)
- **Hardcoded localhost** for DB/cache hosts → service names via config.
- Undocumented runtime dependencies (system packages, fonts, imagemagick, cron jobs) — they must
  become explicit `RUN` installs or separate services.

## Sequencing (each step shippable)

1. **Compose for dependencies only** — containerize Mongo/Redis/etc. for dev while the app runs on
   the host. Instant win, zero risk, kills "works on my machine" for the data tier.
2. **Fix the 12-factor gaps** found above, still uncontainerized — these changes are valuable
   independently and de-risk the cutover.
3. **Containerize the app** — multi-stage Dockerfile (foundations.md), non-root, healthcheck;
   run it in dev/staging via compose until parity is proven.
4. **CI builds the image** (ci-cd-release.md), smoke-tests it (testing.md), and only then does
   production cut over — with the previous deploy method intact as the rollback.

## Modernizing existing Docker usage

Signs of aged Docker in an audit: `docker-compose` v1 CLI / `version:` key in compose files
(long removed — Compose v2+ syntax), single-stage Dockerfiles shipping build tools, root user,
`latest` bases, no `.dockerignore`, no healthchecks, secrets in `ENV`. Each maps to a file in this
folder; fix in the order security → correctness → speed.

## Anti-patterns

- Big-bang "lift and shift into k8s" before the app survives a container restart.
- Volumes as a permanent home for state that belongs in a service.
- Copying the old VM's setup script into one giant `RUN` and calling it a Dockerfile.
