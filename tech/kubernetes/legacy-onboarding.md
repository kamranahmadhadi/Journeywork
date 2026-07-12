# Legacy Onboarding (moving to / maintaining Kubernetes)

> **Kubernetes supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline target: current stable Kubernetes.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Migrating an app INTO Kubernetes

Prerequisite gate: the app already survives containers — the full `tech/docker/legacy-onboarding.md`
sequence (12-factor gaps closed, SIGTERM handled, stateless, images in CI). An app that fails
those isn't "moved to k8s", it's given more ways to fail. Then:

1. Write the minimum manifest set (foundations.md) and deploy to **staging** namespace/cluster;
   run it there until probes, resource requests (from real load — performance.md), and rollouts
   are boring.
2. Data first-decision: managed services vs in-cluster operators (persistence-storage.md) —
   usually the answer is "the database doesn't move, only the app does".
3. Cut traffic over gradually (DNS weight / LB pools), old platform intact as rollback until k8s
   has survived a deploy, a node drain, and a real traffic peak.

## Auditing an EXISTING cluster/deployment setup

The high-signal findings, in the order they bite:

- **Version skew**: cluster more than three minors behind (out of support window) — upgrades are
  now the priority project. Check managed-provider deprecation notices and the deprecated-API
  usage (`kubectl-convert` / Pluto / provider insights) before each hop.
- Workloads without requests/probes/PDBs; single replicas of "production" services.
- Deploys via laptop `kubectl` / floating tags (no GitOps, no audit trail, no rollback).
- Secrets in git or ConfigMaps; cluster-admin spread across humans and CI.
- No NetworkPolicies; Pod Security Standards not enforced.
- Stateful pets nobody knows how to restore (backup/restore drill status).

Write these into `docs/audit.md` per the generic skill; sequence fixes security → correctness →
cost.

## Upgrade cadence (the treadmill is the deal you signed)

Three releases/year, three minors supported — that's roughly an **upgrade every 4–8 months**
forever. One minor at a time (control plane, then node pools), staging cluster first, deprecated
APIs fixed *before* the hop, workload PDBs in place so drains are safe. Managed control planes
(EKS/GKE/AKS) do the masters; the API deprecations and node strategy are still yours.

## Anti-patterns

- Lifting a stateful, SIGTERM-ignoring app into k8s to "modernize" it.
- Skipping minors or letting the cluster fall out of the support window ("we'll batch upgrades").
- Migrating the database into the cluster on day one because the app moved.
- An unaudited cluster treated as fine because "it's been running" (so was the pet server).
