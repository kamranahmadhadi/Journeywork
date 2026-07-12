# Data Access & Caching (Redis as the cache tier)

> **Redis supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first — and the
> app stack's data-fetching file, which owns the primary-store side (repositories, queries). This
> file owns the cache tier for any project that runs Redis. Baseline: current stable Redis.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Cache-aside (the default pattern)

```
read:  GET app:user:123 → hit? return
       miss → repository read → SET app:user:123 EX 300 (+ jitter) → return
write: update the database → DEL app:user:123   (invalidate — don't update the cache in place)
```

- Cache **after** indexing/query work, never instead of it — an indexed primary-store query is
  often fast enough, and a cache over a bad query hides the problem until invalidation bugs
  surface it (the app stacks' performance files agree: index → then cache).
- **TTL on everything** + **jitter** (±10–20%) so a popular key expiring doesn't stampede the
  database; for genuinely hot keys add a short rebuild lock (`SET NX`) so one request rebuilds
  while others serve stale-or-wait.
- Invalidate on write by **deleting** keys — dual-writing cache+DB drifts. Keep an inventory of
  which writes invalidate which key patterns; that inventory is where cache bugs live.
- Cache **serialized DTOs** (JSON), never live objects/entities; **version the key prefix**
  (`app:v2:user:…`) so a shape change is a new namespace, not a poisoned cache that deserializes
  wrong across deploys.
- **Don't cache**: anything authorization-scoped under a shared key (tenant/user leaks), unbounded
  lists, or data where staleness is a correctness bug (balances, inventory) — those read from the
  primary store.

## Client wiring per app stack

- **Node/Express**: node-redis 6.x — one DI-injected client, command timeouts, reconnect strategy;
  cache logic lives inside the repository so callers never know a cache exists.
- **Spring Boot**: the Spring Cache abstraction (`@Cacheable`/`@CacheEvict`) over Redis — set
  **per-cache TTLs** in the cache manager (the default is *no expiry* — an eternal cache is a
  stale-data factory), cache DTOs/records not JPA entities, and remember self-invocation bypasses
  the proxy (an internal call won't hit the cache). If instances may cache independently,
  in-process **Caffeine** is the simpler provider — Redis earns its place when the cache must be
  shared.

## Anti-patterns

- Caching before measuring; caching to avoid writing an index.
- Keys without TTL/namespace/version; updating the cache on write instead of invalidating.
- Serving cached data across users/tenants because the key forgot the scope.
- A cache that must be warm for the service to meet SLO (that's not a cache — it's an unreliable
  primary store).
