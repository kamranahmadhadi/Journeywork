# Performance (Java + Spring Boot)

> **Spring Boot supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current Java LTS, virtual threads, Micrometer.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Measure first (JVM toolbox)

- **Micrometer + Actuator metrics** are built in — HTTP latency percentiles, Hikari pool usage,
  JVM memory/GC, Kafka lag — ship them to Prometheus and look *there* first.
- **Java Flight Recorder** (`-XX:StartFlightRecording` — production-safe overhead) +
  **async-profiler** flamegraphs for CPU/allocation hot spots; heap dumps + MAT for leaks.
- Load-test endpoints (Gatling/k6) with realistic payloads; watch p95/p99, not averages.

## The big levers, in order

1. **Queries** (data-fetching.md): N+1 elimination, projections, indexes — `EXPLAIN` before any
   caching. This is 80% of slow Spring apps.
2. **Virtual threads** (`spring.threads.virtual.enabled=true`, Java 21+): thread-per-request
   scales to blocking I/O without reactive rewrites. Watch for **pinning** (synchronized blocks
   around I/O in old libraries — JFR flags it) and remember the constraint just moves to the
   **Hikari pool**: size the pool for the DB, queue the rest.
3. **Cache** measured hot reads (data-fetching.md) — Caffeine in-process, or Redis when it must
   be shared (`tech/redis/`).
4. **Startup/footprint** when it matters (serverless/scale-to-zero): **CDS/AppCDS + Project
   Leyden-era flags** for JIT warmup, or **GraalVM native image** (`bootBuildImage` supports it) —
   trade build complexity for ~50ms starts; test thoroughly, reflection config is the tax.
5. **GC**: G1 default is right for most services; generational **ZGC** for latency-sensitive
   large-heap ones. Set `-Xmx` from the container limit awareness (JVM reads cgroups —
   `MaxRAMPercentage` ~75% of the pod limit; see tech/kubernetes performance file).

## Spring-specific hygiene

- Beans are singletons — keep them stateless; no per-request object churn in hot paths (map with
  MapStruct, not reflection mappers).
- `@Async`/schedulers: bounded executors, never unbounded queues (memory "leak" with a schedule).
- Lazy-init (`spring.main.lazy-initialization`) only as a dev-loop trick, not a prod startup fix.

## Anti-patterns

- Reaching for WebFlux "for performance" when virtual threads + a bigger pool solve it.
- Caching an unindexed query; tuning GC before fixing N+1.
- `-Xmx` unset in containers (OOMKill roulette) or set ignoring the cgroup limit.
- Optimizing from local-laptop timings instead of Micrometer percentiles under load.
