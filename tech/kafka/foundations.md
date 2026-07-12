# Project Foundations (Apache Kafka — the broker side)

> **Kafka supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first.
> **Baseline: current stable Apache Kafka (KRaft-only).** This is an *infrastructure* folder — it owns the
> broker/cluster/topic side; the app stacks' `messaging-queues.md` files own the client side
> (spring-kafka, @confluentinc/kafka-javascript). Combine: `--stack node-express,kafka`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## KRaft is the architecture (ZooKeeper doesn't exist here)

Kafka 4.x runs metadata on its own **KRaft quorum** — controller nodes running the Raft-based
metadata log. Deployment shapes:

- **Dev/local**: one combined-mode node (broker+controller) in docker-compose — that's the whole
  stack; no second system.
- **Production**: 3 (or 5) **dedicated controller** nodes separate from brokers; controllers are
  small but latency-sensitive (give them stable disks). Any ZooKeeper mention in a runbook or
  tutorial marks it as pre-4.0 — discard it.

## Topics are schema — manage them like it

- **No auto-creation** (`auto.create.topics.enable=false`): a typo'd topic name silently creating
  a 1-partition, RF-1 topic is a classic data-loss story. Topics are declared in code/config
  (IaC, or the app's admin-client startup declaration) with explicit partitions, replication, and
  retention.
- **Naming convention** decided once and documented: `<domain>.<entity>.<event>`
  (`orders.order.created`), plus `.dlq` suffixes — same convention the app-stack files assume.
- **Durability defaults for anything that matters**: replication factor **3**,
  `min.insync.replicas=2`, producers use `acks=all` (client side) — this trio is the "a broker can
  die without losing acked data" contract. RF-1 topics are dev-only.
- Retention is a per-topic decision, not the broker default silently applied (see
  persistence-storage.md).

## Cluster basics worth knowing early

- **Consumer group protocol**: the next-gen rebalance protocol (KIP-848) is the 4.x default —
  faster, mostly-broker-side rebalances; the pre-4.0 "classic" protocol is deprecated as of 4.3.
  Keep clients current so they speak it (see legacy-onboarding.md).
- **Share groups** (queues semantics) exist as of 4.2 — see messaging-queues.md for when to pick
  them over consumer groups.
- 4.3 added **broker cordoning** (mark a broker to receive no new partitions — for safe
  decommissioning) and per-partition size metrics; know they exist before you need them.

## Checklist

- [ ] KRaft topology deliberate (combined dev node; dedicated controllers in prod)
- [ ] Auto-create off; topics declared with explicit partitions/RF/retention
- [ ] RF=3 + min.insync.replicas=2 on production topics
- [ ] Naming convention documented; clients on current protocol
