# Docker — infrastructure supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Container guidance supplementing the generic skills in `skills/`. **This is an infrastructure
folder** — it composes with an app-stack folder rather than replacing one: a project is
`node-express` + `docker`, or `react` + `docker`. The app stack owns what runs; this folder owns
how it's built, shipped, and run in containers. Install together:
`python3 install.py --stack node-express,docker`.

**Baseline: current stable Docker Engine, Compose, BuildKit/buildx.** *Example, as of July 2026
(illustrative, not a pin): Docker Engine 29, Compose v5.*

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | compose-based local dev, healthcheck-gated startup, multi-stage + .dockerignore basics |
| ci-cd-release.md | ci-cd-release | build-once/promote-by-digest, SHA tagging (never `latest`), buildx registry cache, SBOM |
| security.md | security | distroless/non-root, digest pinning + scanning, BuildKit secret mounts, never the docker socket |
| performance.md | performance | layer-order cache discipline, cache mounts, image-size budget, memory limits the runtime respects |
| testing.md | testing | Testcontainers, image smoke tests (SIGTERM!), healthcheck-gated E2E compose |
| legacy-onboarding.md | legacy-onboarding | 12-factor gap audit, stepwise containerization, aged-Docker modernization list |

For running containers in production at scale, see `tech/kubernetes/` — this folder ends where the
orchestrator begins.
