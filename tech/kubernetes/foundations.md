# Project Foundations (Kubernetes)

> **Kubernetes supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill
> first. **Baseline: current stable Kubernetes** (three minor releases/year; only the latest three minors
> are supported — staying current is an operational requirement, not a nice-to-have). This is an
> *infrastructure* folder — it assumes the app is already containerized per `tech/docker/`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Manifests are code

- Manifests live **in the app repo** (`deploy/` or `k8s/`), versioned with the code they deploy.
- **Kustomize** (base + per-environment overlays) for your own apps — plain YAML, no templating
  language. **Helm** for consuming third-party charts (ingress-nginx, Prometheus, operators);
  writing your own chart is justified when you ship the app to others.
- Never `kubectl apply` from a laptop against production — changes flow through git (see
  ci-cd-release.md).

## The minimum viable manifest set (per service)

`Deployment` (or StatefulSet — see persistence-storage.md), `Service`, `ConfigMap` (config),
`Secret` (see security.md), `HorizontalPodAutoscaler`, `PodDisruptionBudget`, and an
`Ingress`/`HTTPRoute` if externally reachable. Every workload declares:

- **resources.requests** (always) and memory limits (see performance.md),
- **liveness + readiness probes** wired to the app's split health endpoints (`/healthz` vs
  `/readyz` — the app-stack ci-cd file defines them; k8s is why they're split),
- a consistent **label set** (`app.kubernetes.io/name`, `/instance`, `/version`) — selectors,
  dashboards, and cost tools all key off labels.

## Namespaces & environments

One namespace per app per environment (`myapp-staging`, `myapp-prod`) as the default isolation
unit — quotas, NetworkPolicies, and RBAC all scope to it. Same manifests, different overlay;
config differences live in the overlay, never in edited-by-hand live objects.

## Local development

You usually **don't need a cluster to develop** — compose covers the inner loop (tech/docker).
Reach for **kind** (or minikube) when the thing you're developing IS the k8s behavior (manifests,
probes, operators), with **Tilt/Skaffold** for the redeploy loop. Keep `kubectl` contexts
color-coded/named so "oops, that was prod" can't happen (`kubectx`, prompt plugins).

## Checklist

- [ ] Manifests in-repo, kustomize overlays per environment; no hand-edited live objects
- [ ] Every workload: requests, probes on split health endpoints, standard labels, PDB
- [ ] Namespace-per-app-per-env; RBAC and quotas scoped to it
- [ ] Cluster version within the supported three-minor window; upgrade path scheduled
