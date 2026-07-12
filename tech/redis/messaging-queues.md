# Messaging & Queues (Redis — pub/sub, Streams, and job queues)

> **Redis supplement** to `skills/messaging-queues/SKILL.md`. Read the generic skill first.
> Baseline: current stable Redis. For the "is Redis enough or do we need Kafka" fork, read this beside
> `tech/kafka/messaging-queues.md`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Three messaging shapes in one server — pick by delivery guarantee

- **Pub/Sub** — fire-and-forget fan-out: **no persistence, no replay; a disconnected subscriber
  simply misses messages.** Right for ephemeral signals (cache invalidation, presence, the
  Socket.IO adapter's fan-out). Wrong for anything someone would call "lost" — that word means
  you wanted Streams.
- **Streams (`XADD`/`XREADGROUP`)** — the real queue/log: persistent (within Redis's durability
  dial — persistence-storage.md), **consumer groups** with per-message ack, pending-entries list
  (PEL) for crash recovery, `XAUTOCLAIM` to steal stuck messages from dead consumers, and
  **cap them** with `XADD ... MAXLEN ~ N` (an uncapped stream is the memory leak with the best
  disguise). This is Redis's answer to the generic skill's at-least-once + idempotent-consumer
  contract — DLQ is your convention: after N delivery attempts (the PEL counts them), move the
  message to `stream:dlq` and ack.
- **Lists (`LPUSH`/`BRPOP`)** — the primitive job queue. Fine for trivial cases; no ack/recovery
  semantics — in practice, use the app stack's queue library built on Redis (**BullMQ** in Node,
  JobRunr-style in JVM) which adds retries, delays, priorities, and scheduling correctly instead
  of hand-rolling them on lists.

## Redis vs Kafka (the honest fork)

Redis Streams comfortably serves single-team scale: background jobs, event feeds within one app,
moderate throughput, bounded retention. Reach for Kafka when you need **long/replayable
retention, many independent consumer groups over the same history, cross-team contracts, or
memory-exceeding volume** — Streams live in RAM (capped), Kafka's log lives on disk (tiered to
object storage). "We outgrew BullMQ/Streams" is a real migration; "we started with Kafka for 50
events/minute" is a real regret. Same generic rule: don't pick the heaviest tool by default.

## Discipline (the generic skill's rules, Redis edition)

- Consumers idempotent (PEL redelivery is routine after crashes); message ids (`stream-id`) make
  dedupe keys easy.
- Keyspace notifications are pub/sub underneath — same no-guarantee caveat; don't build workflows
  on "we'll hear the expiry event".
- The instance running must-not-lose queues uses `noeviction` + AOF (foundations.md /
  persistence-storage.md) — an evicted queue is not a queue.

## Anti-patterns

- Pub/Sub where delivery matters (the #1 Redis messaging mistake).
- Uncapped streams; consumer groups nobody `XAUTOCLAIM`s (silent stuck-message graveyard in the PEL).
- Hand-rolled list-queue with retry/ack logic BullMQ already got right.
- Queues on an `allkeys-lru` cache instance (eviction ate the queue).
