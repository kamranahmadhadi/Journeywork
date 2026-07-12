# Persistence & Storage (Kubernetes)

> **Kubernetes supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill
> first. Baseline: current stable Kubernetes, CSI storage.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The first decision: should the data even live in the cluster?

**Prefer managed data services** (Atlas/DocumentDB for Mongo, managed Redis, managed Kafka/MSK)
over self-hosting in k8s. Stateful workloads are where k8s operational cost concentrates —
upgrades, backups, failover, storage performance are all your pager now. Self-host when data
locality/cost/sovereignty genuinely demands it, and then **only via a mature operator**
(MongoDB Community Operator, Strimzi for Kafka, a Redis operator) — never hand-rolled StatefulSets
for a database you care about.

## When state does live in the cluster

- **StatefulSet** (stable identity, per-pod PVCs via `volumeClaimTemplates`), never a Deployment
  with a shared PVC — most RWO volumes can't multi-attach, and databases don't share data
  directories.
- **StorageClasses**: know your default; SSD-class storage for databases;
  `volumeBindingMode: WaitForFirstConsumer` so volumes land in the pod's zone. Set
  `allowVolumeExpansion: true` — resizing is a PVC edit; shrinking is a migration.
- **Reclaim policy**: `Delete` on a database StorageClass means deleting the PVC deletes the data.
  Production data classes use `Retain`, with the cleanup being a deliberate human act.
- PVCs are namespaced and independent of pods — deleting a StatefulSet keeps its PVCs (by design;
  re-creating it reattaches). Deleting the *namespace* deletes the PVCs.

## Backups are a restore practice, not a checkbox

Application-level backups (mongodump/snapshots via the operator, Kafka is usually re-derivable or
mirrored) on a schedule (CronJob or the operator's mechanism), shipped **off-cluster** (object
storage), plus **Velero** for cluster-state/PV snapshots. A backup that's never been restored in a
drill is a hope, not a backup — schedule restore tests.

## App-level storage rules in k8s

- App pods stay **stateless**: `emptyDir` for scratch (bounded with `sizeLimit`), object storage
  for uploads — a PVC on an app Deployment is usually an architecture smell (see the docker
  legacy-onboarding 12-factor list).
- ConfigMaps/Secrets mounted as files count as "storage" people forget: updates propagate to
  mounts eventually but **the app must re-read them** — env-var injection + rolling restart is the
  predictable path.

## Anti-patterns

- Hand-rolled database StatefulSets when an operator (or a managed service) exists.
- Deployment + shared PVC for anything stateful; RWX assumed available "somewhere".
- `Delete` reclaim policy discovered during an incident; backups without restore drills.
- Treating node-local disk (`hostPath`) as persistence.
