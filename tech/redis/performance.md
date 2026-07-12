# Performance (Redis)

> **Redis supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current stable Redis (recent versions brought major command/throughput gains — re-measure old
> assumptions after upgrading).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The mental model: one command loop

Command execution is effectively **single-threaded** (I/O threads help networking, not command
execution): one slow command stalls *every* client — the same "never block the event loop" rule
as Node, applied to your datastore. Sub-millisecond behavior is the norm; when it isn't, something
specific is wrong.

## The classic offenders

- **O(N) commands on big collections**: `KEYS *` (never in production — `SCAN`), `SMEMBERS` /
  `LRANGE 0 -1` / `HGETALL` on huge structures, `SORT`. Use cursors (`SSCAN`/`HSCAN`), ranges,
  and bounded reads.
- **Big keys**: a 50MB hash or a million-member set makes every touch (and its eventual
  deletion) a latency event — find them (`redis-cli --bigkeys`, `MEMORY USAGE`), shard them
  (`user:123:events:2026-07`), and delete large keys with `UNLINK` (async) never blocking `DEL`.
- **Hot keys**: one celebrity key pins one shard/instance — client-side caching, key replication
  (`key:{1..N}` read fan-out), or local caches in front.
- **Lua/functions and `MULTI/EXEC`** run atomically = they block; keep scripts tiny and bounded.

## Round trips, not just commands

Latency at the app is usually **RTT count**, not Redis time: batch with **pipelining**, use
`MGET`/`MSET`/variadic forms, co-locate app and Redis (same zone), and reuse pooled connections
(the app-stack clients do; verify the pool isn't 1). A loop of 200 GETs is 200 RTTs — one
pipelined batch is ~1.

## Measure (the built-ins are good)

- **`SLOWLOG`** — the slow-command ledger; check it before theorizing.
- **`LATENCY` monitoring / `latency doctor`**, `INFO commandstats` (which commands, what average),
  `INFO stats` (hit rate — `keyspace_hits/misses`: a cache with a 40% hit rate is a design
  problem, not a tuning problem).
- Watch: p99 command latency, connected clients, evicted vs expired keys, fragmentation ratio,
  replication lag. Query Engine (search/vector) workloads: watch its specific memory/CPU — an
  index is a real data structure, not free.

## Anti-patterns

- `KEYS` in a request path; `HGETALL` on unbounded hashes "to be safe".
- N sequential round trips where one pipeline/MGET works.
- Blaming Redis before reading SLOWLOG and hit rates.
- One instance serving cache + sessions + queues + search at three different SLOs (split it —
  foundations.md).
