# Performance (Node.js + Express backend)

> **Node/Express supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current Node LTS, current stable MongoDB.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Measure first (server-side toolbox)

- **Load**: `autocannon` against realistic endpoints — p50/p95/p99 latency + throughput before and
  after any change.
- **CPU**: flamegraphs via `0x` or `clinic flame`; `node --prof` for the raw profile.
- **Event loop**: `perf_hooks.monitorEventLoopDelay()` exported as a metric — event-loop delay IS
  the backend jank metric; alert on it.
- **Queries**: Mongo `.explain("executionStats")` — `totalDocsExamined` >> `nReturned` means a
  missing/wrong index.

## The one Node-specific rule: never block the event loop

One synchronous 200ms operation stalls **every** concurrent request. The usual offenders:
`JSON.parse`/`stringify` on multi-MB payloads, sync crypto (`pbkdf2Sync`, sync bcrypt), `fs.*Sync`
in request paths, catastrophic regexes (ReDoS — see security.md), giant array transforms. Fixes:
async variants (libuv threadpool), **worker threads** for real CPU work (argon2/bcrypt libs
already use the threadpool — one reason they're the standard), streaming instead of buffering.

## Common fixes, in payoff order

1. **Indexes** for every shipped query pattern (persistence-storage.md) — the usual 100x.
2. **Cache-aside** on hot, measured read paths — after indexes, not instead of them; needs a
   cache tier (`tech/redis/data-fetching.md` when the project runs Redis).
3. **Projections + `$in` batching** — don't move whole documents to use two fields (the N+1 file).
4. **Scale out**: Node is single-threaded per process — run one process per core (container
   replicas behind the LB in modern deploys; `node:cluster`/PM2 on bare VMs). Statelessness
   (sessions in a shared store, not process memory) is what makes this free.
5. **Streams** for large exports/uploads (`pipeline()`), pagination everywhere else; compression
   at the reverse proxy rather than in-process when you have one.
6. Tune outbound undici pool/keep-alive for chatty service-to-service paths.

## Anti-patterns

- Caching before indexing; optimizing endpoints nobody measured.
- `await` inside a loop for independent operations (`Promise.all` with bounded concurrency).
- Reading request bodies without size limits, then JSON-parsing a 50MB payload on the event loop.
- One Node process on an 8-core box "because Node is async".
