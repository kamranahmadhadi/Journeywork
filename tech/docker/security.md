# Security (Docker images & containers)

> **Docker supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable Docker Engine, BuildKit.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Image contents

- **Minimal base**: `-slim` variants by default; **distroless** (or Chainguard-style images) for
  the runtime stage when the app doesn't need a shell — no shell means most container-escape
  playbooks stall. Alpine only when you've verified musl compatibility for your stack's native
  deps.
- **Pin by digest** for production bases (`node:24-slim@sha256:…`) — a tag is mutable; a digest is
  what you actually tested. Renovate/Dependabot bumps the digest deliberately.
- **Scan in CI** (Trivy / Docker Scout / Grype) and gate on critical/high CVEs; rebuild regularly
  even without code changes — base images rot.

## Secrets (the classic layer-history mistake)

- **Never `ARG`/`ENV`/`COPY` a secret at build time** — every layer is readable in the image
  history forever, multi-stage or not if it's in the final stage's history. Build-time secret
  needs use **BuildKit secret mounts** (`RUN --mount=type=secret,...`) — available to the command,
  absent from the layers.
- Runtime secrets come from the environment/orchestrator secret store — an image with a secret
  baked in cannot be rotated without a rebuild and is public to anyone who can pull it.
- `.dockerignore` includes `.env`, key files, `.git` (git history in an image is a data breach in
  a tarball).

## Runtime hardening

- **Non-root always**: `USER` directive with a dedicated uid (the `node` user, or `USER 65532` in
  distroless). Root-in-container plus a kernel bug equals root-on-host.
- **Read-only root filesystem** (`--read-only` / `readOnlyRootFilesystem`) with explicit tmpfs
  mounts for scratch paths; drop capabilities (`--cap-drop ALL`, add back only what's proven
  needed); `no-new-privileges`.
- **Never mount the Docker socket** into an app container (`/var/run/docker.sock` = root on the
  host, full stop). CI needs it → isolate the runner, or use rootless builders.
- Resource limits (memory, pids) so one compromised/leaking container can't starve the host.

## Anti-patterns

- `FROM node:latest` in production; unpinned, unscanned bases.
- Secrets in build args, layers, or committed compose files.
- Running as root "because permissions were annoying".
- One mega-image with build tools, source, and runtime all shipped to production.
