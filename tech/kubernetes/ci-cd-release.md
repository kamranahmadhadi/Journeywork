# CI/CD & Release (Kubernetes deployments)

> **Kubernetes supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first —
> and `tech/docker/ci-cd-release.md`, which owns the image side. Baseline: current stable Kubernetes.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## GitOps is the deploy mechanism

- Desired state lives in git; a controller (**Argo CD** or **Flux**) reconciles the cluster to it.
  A deploy is a PR that bumps the image tag (the git SHA tag from the Docker file) in the
  environment overlay — reviewable, auditable, revertible.
- Rollback = `git revert` of that commit. This only works with **immutable image tags** — a
  floating `latest` makes the git history meaningless.
- CI's job ends at "image pushed + overlay bumped" (directly or via the GitOps repo); the deploy
  itself is the controller's job. No `kubectl apply` with god-mode credentials inside CI.

## Rollouts that don't drop traffic

The whole zero-downtime story is three pieces working together:

1. **RollingUpdate** strategy (`maxUnavailable: 0, maxSurge: 1` for small deployments) — new pods
   come up before old ones die.
2. **Readiness probes** gate traffic: a pod receives requests only when `/readyz` passes; a pod
   failing readiness is removed from endpoints *without* being killed (that's liveness — confusing
   the two causes restart storms; see the app stack's health-split rule).
3. **Graceful termination**: on scale-down/replace, k8s sends SIGTERM, waits
   `terminationGracePeriodSeconds`, then SIGKILL. The app's SIGTERM drain (app-stack ci-cd file)
   plus a `preStop` sleep of a few seconds (lets endpoint removal propagate) is what makes this
   clean. An app that ignores SIGTERM drops requests on **every** deploy.

Verify with `kubectl rollout status`; keep `revisionHistoryLimit` sane; progressive delivery
(Argo Rollouts/Flagger canaries) once basic rollouts are boring.

## Migrations & release order

Database migrations run as a **Job** before the new Deployment takes traffic (init containers run
per-pod — wrong tool for run-once migrations), and stay backward-compatible with the previous
version since old and new pods overlap during rollout (same rule as the app-stack file, enforced
harder here).

## Anti-patterns

- `kubectl set image`/`apply` from laptops or CI as the production deploy path.
- Floating tags + `imagePullPolicy: Always` as a "deploy" mechanism.
- Liveness probes that check dependencies (Redis blip → cluster-wide restart storm).
- Migrations in init containers, or new code that can't run against the old schema.
