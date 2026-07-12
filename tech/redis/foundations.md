# Project Foundations (Redis — the server side)

> **Redis supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first.
> **Baseline: current stable Redis.** This is an *infrastructure* folder — it owns the server,
> data modeling, and ops; the client side lives in each app stack (node-redis in
> `tech/node-express/`, Spring Data Redis in `tech/spring-boot/`). Combine:
> `--stack node-express,redis`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## What Redis 8 is (bigger than "a cache")

The 8.x line folded the former Stack modules into core: **JSON documents**, the **Redis Query
Engine** (secondary indexes + search over hashes/JSON, including vector search), **time series**,
**probabilistic structures** (Bloom/cuckoo filters, top-k, t-digest), and **vector sets** (beta) —
plus major performance work. Two consequences: you may not need a second system for
search/JSON/vectors at moderate scale, and "which Redis" matters (pre-8 servers don't have these
without Stack modules — version policy applies).

**Licensing note**: 8.0 restored an open-source option (tri-license incl. AGPLv3). **Valkey** is
the Linux-Foundation fork from the 7.4 license era — protocol-compatible with classic commands but
diverging; an estate running Valkey ≠ Redis 8 features (see legacy-onboarding.md).

## The first two configs (before any feature work)

1. **`maxmemory`** — set it explicitly; an unbounded Redis grows until the OOM killer picks a
   victim (possibly your app).
2. **`maxmemory-policy`** — match the role: `allkeys-lru`/`allkeys-lfu` for a pure cache;
   `noeviction` (+ monitoring) when it holds sessions/queues/anything that must not silently
   vanish — eviction eating sessions is a mass-logout incident, not a cache miss.

One Redis, one role: don't mix "evictable cache" and "must-not-evict sessions" in the same
instance — run two (they're cheap) with policies matching each role.

## Deployment shapes

- **Single instance** — dev, and small non-critical caches.
- **Replica + Sentinel** — HA with automatic failover for single-node-sized data. The classic
  production default.
- **Redis Cluster** — data sharded across nodes when one node's memory/throughput isn't enough;
  costs multi-key operation constraints (hash tags to co-locate keys).
- **Managed** (cloud provider / Redis Cloud) — the usual right answer; same version-feature
  awareness applies.

## Data modeling (pick the structure, don't string-everything)

Strings for blobs/counters; **hashes** for objects (field-level access, memory-efficient);
sets/sorted sets for membership/ranking; **streams** for logs/queues (messaging-queues.md);
**JSON** when documents + path access or Query Engine indexing earn it. Key naming is a contract:
`app:feature:entity:id`, documented, with TTLs per namespace (the app-stack files enforce this
from the client side).

## Checklist

- [ ] maxmemory + eviction policy set per instance role; one role per instance
- [ ] Deployment shape deliberate (Sentinel/Cluster/managed); version's feature set known
- [ ] Key namespace convention documented; TTL discipline per namespace
- [ ] License/fork implications checked for your distribution model
