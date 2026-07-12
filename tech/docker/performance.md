# Performance (Docker builds & images)

> **Docker supplement** to `skills/performance/SKILL.md`. Read the generic skill first — here
> "performance" means build speed, image size, and container runtime behavior.
> Baseline: current stable Docker Engine, BuildKit.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Build speed = cache discipline

- **Layer order is the whole game**: least→most volatile. Copy dependency manifests
  (`package.json` + lockfile) and install **before** copying source — then editing source reuses
  the cached install layer. One `COPY . .` at the top invalidates everything on every keystroke.
- **Cache mounts** for package managers: `RUN --mount=type=cache,target=/root/.npm npm ci` —
  persists the download cache across builds without baking it into a layer.
- CI runners are ephemeral → **registry-backed buildx cache** (see ci-cd-release.md); measure
  cold vs warm build times and treat regressions like perf bugs.
- A comprehensive `.dockerignore` shrinks the build context (the "sending build context … 800MB"
  line is your clue).

## Image size

- Multi-stage: runtime stage gets built artifacts + production deps only (`npm ci --omit=dev`),
  never compilers or source.
- Slim/distroless bases (security.md agrees); combine cleanup into the same `RUN` layer as the
  install that created the mess — a later `rm` doesn't shrink earlier layers.
- Measure with `docker history` / **dive**; put an image-size check in CI the same way web stacks
  budget bundle size. Size is pull time, which is deploy/scale-out/cold-start time.

## Runtime

- **Set memory limits, and make the runtime respect them**: container-aware runtimes (Node ≥ recent,
  JVM ≥ 11) read cgroup limits, but tune heap flags where the default is wrong — an unlimited heap
  inside a 512MB cgroup is an OOMKill schedule.
- CPU limits cause throttling surprises — start with requests/no-limit or generous limits and
  measure (the Kubernetes file covers the requests/limits debate properly).
- One process per container; `init: true` (or tini) so signals and zombies behave — signal
  handling is what makes the app stack's graceful shutdown actually run.
- Log to stdout/stderr, unbuffered; no log files inside containers.

## Anti-patterns

- `COPY . .` before dependency install (the eternal cache miss).
- "Fixing" image size with `rm -rf` in a separate layer.
- No memory limits (host OOM roulette), or limits the app runtime ignores.
- Baking data/state into the writable container layer instead of volumes.
