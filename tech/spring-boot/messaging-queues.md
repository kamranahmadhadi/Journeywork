# Messaging & Queues (Java + Spring Boot — Kafka)

> **Spring Boot supplement** to `skills/messaging-queues/SKILL.md`. Read the generic skill first.
> Baseline: Spring for Apache Kafka against current stable Kafka (KRaft-only brokers).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **spring-kafka** (via the Boot starter): `KafkaTemplate` to produce, `@KafkaListener` to
  consume, all broker/serde config under `spring.kafka.*` properties. The Java client is Kafka's
  first-class client — none of the JS-world client drama applies here.
- Same wrapping rule as every stack: producers/consumers live in the feature's messaging adapter;
  services publish **domain events** through an interface, not `KafkaTemplate` directly.

## Serialization & contracts

- Typed events: JSON via `JsonSerializer`/`JsonDeserializer` with the **type mappings allowlist**
  configured (never `*` trusted packages — deserialization of arbitrary types is a vulnerability
  class, security.md), or Avro/Protobuf + Schema Registry where the org runs one.
- Wrap the deserializer in **`ErrorHandlingDeserializer`** — otherwise one un-deserializable
  message poison-loops the container before your code ever runs.
- Events carry `eventId` + `version`; consumers validate (Bean Validation on the payload record)
  before acting.

## Consumers (the discipline)

- **Idempotent handlers** (dedupe on eventId / upsert) — rebalances and redeliveries are routine;
  at-least-once is the contract.
- **Retry → DLT built in**: `DefaultErrorHandler` with backoff → dead-letter topic, or
  `@RetryableTopic` for declarative retry-topics + DLT. A poison message must park in the DLT,
  not block the partition; alert on DLT depth and **consumer lag** (Micrometer exposes both).
- Concurrency = partition-bounded (`concurrency` on the listener container); ordering only within
  a partition key — same keying rules as the generic skill.
- Graceful shutdown: Boot stops listener containers on SIGTERM before closing pools — don't
  circumvent it with custom executors that outlive the context.

## Producing safely

- **Transactional outbox** for DB-write + publish atomicity (same pattern as every stack): event
  row in the same DB transaction, a relay publishes. Spring Modulith ships an event-publication
  registry that implements this if you want it managed.
- Fire-and-forget `kafkaTemplate.send()` inside a request returns a future — handle the failure
  callback or you have silent loss; never block a request thread awaiting acks without a timeout.

## When Kafka is overkill

In-process reactions → application events (`@TransactionalEventListener`); simple background jobs
→ a scheduler (`@Scheduled`/Quartz/JobRunr). Kafka earns its cost with replay, fan-out, and volume.

## Anti-patterns

- `@KafkaListener` bodies doing business logic inline instead of delegating to a service.
- Default deserializer trusting all packages; no ErrorHandlingDeserializer.
- No DLT ("we'll redeploy") — the partition stays blocked meanwhile.
- Publishing inside `@Transactional` without an outbox and assuming both committed.
