# Kubernetes — infrastructure supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Orchestration guidance supplementing the generic skills in `skills/`. **This is an infrastructure
folder** — it layers on top of `tech/docker/` (the app must be containerized first) and composes
with an app-stack folder: a production backend is `node-express` + `docker` + `kubernetes`.
Install together: `python3 install.py --stack node-express,docker,kubernetes`.

**Baseline: current stable Kubernetes** — three minor releases/year, only the latest three
supported, so version currency is an operational duty. *Example, as of July 2026 (illustrative,
not a pin): Kubernetes 1.36.* Manifests as code (kustomize overlays),
GitOps as the deploy path.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | in-repo manifests, kustomize overlays, minimum manifest set, namespace-per-env, kind/Tilt |
| ci-cd-release.md | ci-cd-release | GitOps (Argo/Flux), zero-downtime rollout triad (rolling+readiness+SIGTERM), migrations as Jobs |
| security.md | security | Pod Security `restricted`, External Secrets, least-privilege RBAC, default-deny NetworkPolicies |
| performance.md | performance | requests from measurement, memory limit=request, CPU-throttling skepticism, HPA/PDB/spread |
| persistence-storage.md | persistence-storage | managed-vs-operator decision, StatefulSet+PVC rules, Retain policy, restore drills |
| legacy-onboarding.md | legacy-onboarding | docker-first migration gate, cluster audit list, the 3-releases/year upgrade treadmill |

The zero-downtime story threads through three layers deliberately: the app stack implements
SIGTERM draining and split health endpoints → `tech/docker` smoke-tests them in the image → this
folder wires them to probes and rollout strategy. Read all three when touching deploy behavior.
