# Data Access & Caching (Node.js — MongoDB)

> **Node/Express supplement** to `skills/data-fetching/SKILL.md`. Read the generic skill first —
> server-side, "the data layer owns server state" means repositories over MongoDB.
> Baseline: current stable MongoDB.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Repository standards (Mongo)

- One repository per aggregate/domain; returns domain types, not raw documents — zod-parse (or let
  Mongoose validate) at the boundary so a legacy-shaped document fails loudly at the edge.
- **Projections always** (fetch the fields you use, not whole documents); batch lookups
  (`$in` on ids) instead of N queries in a loop — the backend N+1.
- **Cursor-based pagination** (range on an indexed field + limit) — `skip/limit` degrades linearly
  with depth.
- Aggregation pipelines live in the repository with a comment explaining each stage; anything past
  ~5 stages deserves a test with fixture data.

## Caching (only if the project runs a cache tier)

Measure first — an indexed Mongo query is often fast enough (see performance.md). When a measured
hot path justifies a shared cache and the project runs Redis, apply cache-aside per
`tech/redis/data-fetching.md` (jittered TTLs, invalidate-by-delete, versioned keys), inside the
repository so callers never know a cache exists.

## Read paths that skip the cache deliberately

Change streams (Mongo) feed real-time consumers (see realtime-sockets.md) and the outbox relay
(see messaging-queues.md) — those read the log, not the cache.

## Anti-patterns

- Caching before measuring (an indexed Mongo query is often fast enough — see performance.md).
- Fetching full documents to use two fields; loops of `findOne` where one `$in` works.
