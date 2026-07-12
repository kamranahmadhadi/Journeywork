# Messaging & Queues (Node.js — Kafka)

> **Node/Express supplement** to `skills/messaging-queues/SKILL.md`. Read the generic skill first.
> Baseline: current stable Apache Kafka (KRaft-only — ZooKeeper is gone from the 4.x line).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Broker**: Kafka 4.x runs **KRaft-only** — no ZooKeeper anywhere, including local dev (a
  single-node KRaft broker in docker-compose is all you need). Pre-4.0 ops guides that mention
  ZooKeeper are obsolete.
- **Client**: **`@confluentinc/kafka-javascript`** — Confluent's GA client, librdkafka-based, with
  a **KafkaJS-compatible API**. Plain **KafkaJS is unmaintained** (no release since early 2023) —
  don't start new work on it; the Confluent client's compat layer makes migration mostly
  import-swapping (see legacy-onboarding.md).
- Wrap producer/consumer in `data/` behind interfaces (`EventPublisher`, per-feature consumers) —
  services publish domain events; nothing outside `data/` imports the Kafka client.

## Topics & keys

- Partition key = the entity id whose events must stay ordered (`orderId`, `userId`). Ordering
  exists **only within a partition** — never assume cross-key order.
- Topic naming convention (`<domain>.<entity>.<event>` e.g. `orders.order.created`), documented in
  one place; payloads are zod-validated typed events with an explicit `version` field (or use
  Schema Registry with the Confluent client if the org runs one).

## Consumers (where the discipline lives)

- Consumer groups per service; **handlers idempotent** (dedupe on event id / upsert) — rebalances
  and redeliveries are routine.
- **Retry → DLQ**: on handler failure retry with backoff; after N attempts produce the message +
  error to `<topic>.dlq` and continue. A poison message must never block the partition.
  Monitor the DLQ and **consumer lag** as first-class alerts.
- **Graceful shutdown**: on SIGTERM disconnect the consumer (finishes in-flight, commits offsets)
  before closing DB connections — wire it into the shutdown sequence in ci-cd-release.md.

## Outbox (DB write + event, atomically)

Write the event to an `outbox` collection in the same Mongo transaction as the state change; a
relay tails the outbox (or a Mongo **change stream**) and produces to Kafka, marking rows
published. Never `await producer.send()` inline after a DB write and hope both succeed.

## When Kafka is overkill

Simple background jobs → **BullMQ** (Redis-backed job queue: retries, delays, priorities —
requires the project to run Redis, see `tech/redis/`); ephemeral fan-out → Redis pub/sub (same
caveat). Kafka earns its ops cost with replay, multiple consumer groups, and high-throughput
streams — not with "send email on signup".

## Anti-patterns

- New code on unmaintained KafkaJS; ZooKeeper-era configs/tutorials.
- Random/absent partition keys for entities that need ordered events.
- `await` on produce inside a request path with no timeout/fallback (broker blip → API outage).
- No DLQ ("we'll just fix and redeploy") — the partition stays blocked meanwhile.
