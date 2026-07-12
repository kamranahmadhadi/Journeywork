# Persistence & Storage (Redis)

> **Redis supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill first.
> Baseline: current stable Redis.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The honest frame: memory-first, durability-second

Redis durability is a dial, not a default — decide per instance role:

- **Pure cache** → persistence **off** (or RDB only for warm restarts). Losing it means cold
  caches, not lost data; don't pay AOF overhead for rebuildable state.
- **Sessions / rate limits / queues** → **AOF with `appendfsync everysec`** — the standard
  trade: at most ~1s of writes lost on a crash. `always` is available and slow; know you're
  choosing it.
- **RDB + AOF together** is the recommended durable setup (RDB for fast restarts/backups, AOF for
  recency).
- **System of record** → that's the app's database (Mongo/Postgres per the app stack). If losing
  a Redis key means unrecoverable business data, the design is wrong — Redis-as-primary-store is
  a deliberate architecture with replication + AOF-always + backups, not a default that happened.

## Replication & failover reality

Replication is **asynchronous**: a failover can lose the last moments of acked writes — the same
class of window as AOF everysec. Sentinel/Cluster failover is availability engineering, not a
durability guarantee. Design consumers of Redis data to tolerate small loss windows (idempotent
rebuilds, re-login, recompute) — that tolerance is what makes Redis the right tool.

## Memory IS the capacity plan

- Size = working set + structure overhead + replication buffers + fragmentation headroom
  (`INFO memory`, `MEMORY USAGE key` on samples; watch `mem_fragmentation_ratio`).
- **TTL discipline** (every key, unless deliberately permanent) is what makes capacity stable —
  an instance that only grows is a leak wearing a cache costume. Expiry is lazy+active: expired
  keys still count until reclaimed; don't panic-size off momentary spikes.
- 8.x structure choices change the math meaningfully (hash vs string-per-field; 8.4+ JSON numeric
  arrays are dramatically smaller) — model realistic data and measure, don't extrapolate from
  toy keys.

## Backups

RDB snapshots shipped off-box on a schedule (or the managed service's backups) — and, per the
toolkit-wide rule, a restore drill actually run. AOF rewrite (`auto-aof-rewrite-*`) keeps the log
bounded; know the restart-replay time your AOF size implies.

## Anti-patterns

- AOF-everything on a pure cache (latency + disk for rebuildable data).
- Treating Sentinel failover as "no data loss" (async replication says otherwise).
- No maxmemory + persistence on: the disk fills *after* the memory did.
- Business-critical records living only in Redis "temporarily" since 2024.
