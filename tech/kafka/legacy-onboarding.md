# Legacy Onboarding & Upgrades (Apache Kafka)

> **Kafka supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline target: current stable Kafka, KRaft.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The one big cliff: ZooKeeper → KRaft

Kafka 4.0 **removed** ZooKeeper mode entirely — a ZK-based cluster cannot upgrade straight to 4.x.
The path is fixed:

1. Upgrade the ZK cluster to a **3.9.x bridge release**.
2. Run the **KRaft migration** (provision controllers, migrate metadata, dual-write window,
   finalize off ZooKeeper) — rehearse on staging; the process is documented and reversible until
   finalized, but it's an operation, not a config flip.
3. Then upgrade 3.9 (KRaft) → 4.x normally.

Any audit of an existing cluster starts with "ZK or KRaft?" — it determines the whole plan.

## Audit points for an existing cluster/estate

- **Version + protocol**: broker version and `inter.broker.protocol` state; clients on the
  deprecated **classic consumer protocol** (4.3 deprecates it — flushing it out is prep for
  future removal). Old client libraries (KafkaJS in Node estates — see the node-express file)
  are part of this inventory.
- **Durability posture**: RF-1 or `min.insync.replicas=1` topics in production, unclean leader
  election on, `acks=1` producers — silent-data-loss configs that predate current owners.
- **Security posture**: PLAINTEXT listeners, no ACLs, shared principals (security.md) — common in
  clusters that grew from a POC.
- **Topic hygiene**: auto-created 1-partition topics, orphaned topics, no naming convention,
  retention defaults everywhere; partition sprawl.
- **Ops maturity**: lag/ISR alerting, rebalance runbooks, and whether anyone has ever
  decommissioned a broker cleanly (4.3's cordoning helps going forward).

Write it into `docs/audit.md` per the generic skill; sequence durability → security → hygiene.

## Ongoing upgrade cadence

Kafka does ~3 releases/year; rolling upgrades are routine when you stay close to current:
roll brokers one at a time on the new version, bump metadata/feature versions after
(`kafka-features`), controllers first where applicable. Read each release's upgrade notes for
protocol/config deprecations — the 4.x line has been steadily retiring pre-4.0 behavior. Clients
upgrade independently (bidirectional compatibility is wide) but shouldn't lag majors.

## Anti-patterns

- Attempting ZK-cluster → 4.x directly (unsupported; the 3.9 bridge is mandatory).
- Migrating to KRaft and 4.x and new client majors in one maintenance window.
- Treating the durability-posture findings as "works fine so far" (it does — until the first
  broker loss).
- Leaving the estate on an old version because "Kafka never breaks" while deprecations accumulate
  toward a forced, giant hop.
