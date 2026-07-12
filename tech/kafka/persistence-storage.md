# Persistence & Storage (Apache Kafka — retention as a design surface)

> **Kafka supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill first.
> Baseline: current stable Kafka.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Retention is a per-topic product decision

- **`retention.ms` / `retention.bytes`** per topic, chosen from the question "who might need to
  replay this, and how far back?" — not the broker default silently inherited. Integration-event
  topics often want days; audit/event-source streams want long retention (see tiered storage);
  ephemeral signals want hours.
- Retention is when data *becomes eligible* for deletion (segment-granular), not a precise TTL —
  never build compliance guarantees on retention timing alone (see security.md's PII rules).
- **Compacted topics** (`cleanup.policy=compact`) are the "latest state per key" store — retention
  semantics don't apply to the last value; deletion is an explicit **tombstone** (null value per
  key). Compaction lag is tunable; until it runs, old values remain readable.

## Tiered storage (4.x: production-usable; 4.3: safer + faster)

Old log segments offload to object storage; brokers keep the hot tail locally. What it buys:
**long retention without long disks**, faster broker replacement/rebalancing (less local state to
move — improved further by 4.3's KIPs). What it costs: remote reads are slower — replay-from-
1-month-ago is a batch concern, not a hot path. Enable per topic
(`remote.storage.enable=true`) where retention economics justify it; keep hot-path topics local.

## Disks & durability knobs

- Log dirs on fast storage; brokers rely on the OS **page cache** (performance.md) — RAM is part
  of the storage design.
- The durability contract is **replication, not fsync**: RF=3 + `min.insync.replicas=2` +
  `acks=all` (foundations.md), and leave `unclean.leader.election.enable=false` — turning it on
  trades durability for availability and silently truncates acked data on failover.
- Size disks for retention × throughput × RF with headroom; per-partition size metrics (4.3) show
  where the bytes actually live.

## Is Kafka your database now?

Retention + compaction + replay make it tempting. The honest split: Kafka is excellent as the
**log of record** (event sourcing with long/compacted retention, rebuildable projections) —
but queries, indexes, and ad-hoc reads live in the projections (Mongo/Postgres/Redis per the app
stack), rebuilt from the log. "Query the topic" is not a service's read path.

## Anti-patterns

- Broker-default retention inherited by every topic unexamined.
- Compacted topic without a tombstone strategy ("deleted" keys that never die).
- `unclean.leader.election=true` to make an alert go away.
- Tiered storage on a latency-sensitive hot topic; or 90-day local retention on broker NVMe
  because nobody enabled tiering.
