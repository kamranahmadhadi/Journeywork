# Messaging & Queues (Apache Kafka — broker-side design)

> **Kafka supplement** to `skills/messaging-queues/SKILL.md`. Read the generic skill first; the
> app stacks' messaging-queues.md files cover client code. Baseline: current stable Kafka.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Consumer groups vs share groups (pick the semantics, 4.2+)

- **Consumer groups** (the classic model): each partition owned by exactly one group member —
  ordered-per-key streaming, replayable, offset-based. The default for event streams and anything
  where per-key ordering matters.
- **Share groups** (KIP-932 "Queues for Kafka", production-ready since 4.2): members
  **cooperatively** consume without partition ownership; **per-record acknowledgement** and
  delivery-attempt counting — real queue semantics on Kafka. Pick them for work-queue loads
  (many workers, no ordering requirement, per-message retry/ack), where consumer-count was
  previously capped by partition count. Don't use them where ordering matters.

This resolves the generic skill's "queue vs stream" fork *within* Kafka — but a simple job queue
with delays/priorities is still often better served by the app stack's job queue (BullMQ, JobRunr).

## Partitioning (the decision you can't easily undo)

- Partition count = max parallelism for consumer groups; size it from target throughput ÷
  per-consumer throughput with headroom (say 2–3×). Adding partitions later **breaks key→partition
  mapping** (same key starts landing elsewhere — ordering discontinuity), so start deliberately;
  don't start with 100 "just in case" (overhead per partition is real).
- Key choice is the ordering contract (generic skill); a hot key (one giant tenant) serializes on
  one partition — design keys so load spreads.

## Delivery semantics knobs (broker+client contract)

- The durability trio: RF=3, `min.insync.replicas=2`, `acks=all` (foundations.md).
- **Idempotent producers** are default-on — keep them; **transactions** (exactly-once *within
  Kafka*, read-process-write) only when consuming-and-producing atomically between topics; they
  don't make your DB side effects exactly-once (the outbox in the app-stack files does that).
- Retries and DLQs are consumer-side conventions (`<topic>.dlq`) — the broker doesn't provide
  them; the app-stack files implement them.

## Compaction vs deletion

`cleanup.policy=delete` (time/size retention) for event streams; `compact` for changelog/
latest-state-per-key topics (entity snapshots, connector state) — compaction keeps the last value
per key, which is a different product than history. `compact,delete` combines both. A compacted
topic with null-value tombstones is how you actually delete a key.

## Anti-patterns

- Adding partitions to a keyed topic casually (silent ordering break).
- Share groups where per-key ordering was the requirement.
- Kafka transactions expected to cover DB writes (outbox exists for that).
- One do-everything topic, or per-tenant topic sprawl (thousands of topics = metadata pressure) —
  key by tenant instead.
