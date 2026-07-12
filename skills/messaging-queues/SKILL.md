---
name: messaging-queues
description: Asynchronous messaging for any system — queues, streams, and pub/sub; delivery semantics, idempotent consumers, ordering, dead-letter queues, and the outbox pattern. Use when services communicate through events/messages (Kafka, RabbitMQ, SQS, Redis Streams) or when designing event-driven flows.
---

# Messaging & Queues

## Pick the right shape

- **Queue** (work distribution, each message consumed once): background jobs, task fan-out.
- **Stream/log** (replayable, ordered, many consumer groups): event sourcing, integration events,
  analytics feeds.
- **Pub/sub** (fire-and-forget fan-out, no replay): cache invalidation, presence, ephemeral signals.

Don't pick the heaviest tool by default — a job queue or the database often suffices until
throughput or fan-out proves otherwise.

## Delivery semantics (the part that bites)

- Assume **at-least-once** delivery — duplicates and redelivery are normal, not errors. "Exactly
  once" end-to-end only exists if *your handler* makes it true.
- Therefore: **every consumer is idempotent.** Dedupe on a message/business key, use upserts, or
  make the operation naturally idempotent. This is the single most important rule in this skill.
- **Ordering** is only guaranteed within a partition/key (if at all) — design so cross-key order
  doesn't matter, and pick partition keys so the events that *must* be ordered share one.

## Reliability patterns

- **Retry with backoff, then dead-letter.** A message that keeps failing (poison message) must not
  block the queue forever — after N attempts route it to a **DLQ** with the error attached, alert,
  and move on. A DLQ nobody monitors is a black hole; review it.
- **Outbox pattern** for "write to DB *and* publish an event" atomicity: write the event into an
  outbox table/collection in the same transaction as the state change; a relay publishes from the
  outbox. Publishing directly after a DB write means one of the two will eventually be lost.
- **Graceful shutdown**: stop consuming, finish in-flight messages, commit offsets/acks, then exit —
  or redeliveries spike on every deploy.
- **Backpressure**: bound concurrency per consumer; monitor **consumer lag** as a first-class
  health metric.

## Message contracts

- Messages are API: validate every consumed payload at the boundary (schema registry or typed
  parsing); version the schema and evolve compatibly (add optional fields; never repurpose).
  Unknown/invalid message → DLQ + log, never a crash-loop.
- Keep payloads small — carry IDs and fetch details, or use a claim check (blob store pointer) for
  large data.

## Anti-patterns

- Non-idempotent consumers ("it'll only be delivered once").
- Using the broker as a database (unbounded retention as the source of truth without design).
- Sync-request/response tunneled through a queue everywhere (a distributed monolith with extra latency).
- Publishing inside a DB transaction's success path without an outbox (dual-write inconsistency).
- One giant topic/queue for everything, or a partition key that serializes all traffic.

## Checklist

- [ ] Right shape (queue vs stream vs pub/sub) for the job
- [ ] Consumers idempotent; duplicates and redelivery tested
- [ ] Retry → DLQ path exists and is monitored; poison messages can't block
- [ ] DB-write + publish goes through an outbox (or is explicitly tolerated)
- [ ] Payloads validated + versioned; consumer lag monitored; shutdown drains cleanly

## Stack-specific notes

Everything above applies to any broker. Before implementing, check
`tech/<stack>/messaging-queues.md` in this same `.claude` directory (e.g.
`tech/node-express/messaging-queues.md`) and read it if it exists — it holds the broker/client
specifics. Add new stack-specific lessons there, not here.
