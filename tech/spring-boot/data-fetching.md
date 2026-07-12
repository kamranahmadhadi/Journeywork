# Data Access & Caching (Java + Spring Boot)

> **Spring Boot supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first —
> server-side this means repositories, transaction boundaries, and the cache tier.
> Baseline: current stable Spring Boot, Spring Data.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Query discipline (where JPA performance lives or dies)

- **N+1 is the defining failure mode**: iterating a collection of entities and touching a lazy
  association fires one query per row. Fixes, in order: **projections** (interface/record
  projections fetch exactly the needed columns), `JOIN FETCH`/`@EntityGraph` for genuinely needed
  graphs, batch fetching as a mitigation. Turn on SQL logging in dev and *look* at what a request
  executes; add a test asserting query count on hot paths (e.g. Hypersistence Utils' assertions).
- **Pagination**: `Pageable` everywhere a list can grow; keyset/cursor pagination (Spring Data
  supports scrolling) for deep lists — `OFFSET 500000` degrades like `skip` does in Mongo.
- **Transactions**: `@Transactional` at the service method; `readOnly = true` on read paths (real
  optimizations + intent). Keep transactions short — no outbound HTTP/Kafka calls inside one
  (that's what the outbox is for — messaging-queues.md).

## Caching (`@Cacheable` done carefully)

- Spring Cache abstraction: `@Cacheable(cacheNames = "user", key = "#id")` on service reads,
  `@CacheEvict` on writes — declarative cache-aside. **Pick the provider deliberately**:
  **Caffeine** (in-process) when per-instance caches are acceptable; **Redis** when the cache must
  be shared across instances — that requires the project to run Redis (`tech/redis/`, incl. the
  cache-aside rules in its data-fetching.md).
- **Configure TTLs per cache** in the cache manager (Redis's default is *no expiry* — an eternal
  cache is a stale-data factory); version cache names on shape changes (`user-v2`) since
  serialized DTOs must deserialize cleanly across deploys.
- Cache **DTOs/records, not entities** (detached lazy proxies don't serialize; entity caches
  belong to Hibernate's second-level cache, which you enable only with a reason).
- Same exclusions as every stack: nothing authorization-scoped under a shared key, nothing where
  staleness is a correctness bug.

## Events over polling

Mongo change streams' equivalent here: transactional outbox + Kafka (messaging-queues.md), or
`@TransactionalEventListener(phase = AFTER_COMMIT)` for in-process reactions that must not fire on
rollback.

## Anti-patterns

- `findAll()` then filtering in Java; entity graphs fetched to read two fields.
- `@Cacheable` on methods with side effects, or self-invocation expecting the proxy to cache
  (internal calls bypass proxies — same trap as `@Transactional`).
- Caching before an `EXPLAIN`/index pass (same order as every backend: index → then cache).
- One giant `@Transactional` wrapping HTTP calls, Kafka sends, and three aggregates.
