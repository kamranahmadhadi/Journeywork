# CI/CD & Release (Docker images)

> **Docker supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first.
> Baseline: current stable Docker Engine, BuildKit/buildx, any OCI registry.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Build once, promote everywhere

The generic skill's "build one artifact, promote it through environments" — the image IS that
artifact. CI builds it once on merge, tags it, pushes it; staging and production run the **same
digest** with different runtime config. Rebuilding per environment forfeits the guarantee.

## Tagging strategy

- Every image gets the **git SHA tag** (`app:3f2a91c`) — immutable, traceable, what deploys
  reference. Semver tags (`app:1.4.2`) on releases for humans.
- **`latest` is not a deploy target** — it's mutable; a deploy pinned to `latest` is a deploy
  pinned to "whatever happened most recently". Production references SHA tags or digests
  (`app@sha256:…`).

## Fast, correct CI builds (BuildKit)

- Use **buildx** with a registry-backed cache (`--cache-from`/`--cache-to type=registry`) so CI
  runners without local state still hit the layer cache — the difference between 30s and 8min
  builds.
- **Multi-arch** when targets differ (`--platform linux/amd64,linux/arm64` — Apple-silicon dev +
  amd64 prod is the common pair); build both in CI, not "works on my Mac".
- Generate **SBOM + provenance attestations** (`--sbom=true --provenance=true`) — supply-chain
  metadata is cheap at build time and demanded at audit time.
- Lint the Dockerfile in CI (hadolint) next to the app's linters.

## Release mechanics

- Registry: one per org (GHCR/ECR/GCR/Harbor); CI pushes with a scoped token; production pulls
  with a read-only credential.
- Image scan gate before push/promote (see security.md) — a critical CVE in the base image fails
  the pipeline, not the postmortem.
- Retention policy on the registry (keep releases + recent SHAs) so it doesn't become an unbounded
  blob store.
- Rollback = deploy the previous SHA tag — which only works if images are immutable and config is
  external (foundations.md). Test the rollback path, not just the deploy path.

## Anti-patterns

- Deploying `latest`; retagging an existing tag to point at new bytes.
- Building on the production host, or different Dockerfiles per environment.
- Secrets passed as `ARG`/`ENV` at build time (they persist in layer history — see security.md).
- CI cache disabled "for cleanliness" (correctness comes from lockfiles, not cold builds).
