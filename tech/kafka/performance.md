# Performance (Apache Kafka)

> **Kafka supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current stable Kafka.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Measure first (the metrics that matter)

- **Consumer lag** is the product-level health metric — export it (client metrics or an exporter)
  and alert on trend, not just threshold.
- Broker-side: request-handler/network-processor idle ratio (saturation), **under-replicated /
  under-min-ISR partitions** (durability at risk — page on it), request latency percentiles,
  per-partition size (a 4.3 metric — finds the hot/giant partitions).
- Producer/consumer client metrics: batch size actually achieved, record-queue time, fetch
  latency. Tuning without these is guessing.

## Producer throughput (client knobs, broker consequences)

Throughput comes from **batching**: `linger.ms` (5–20ms buys large batches for tiny latency cost)
+ `batch.size` + **compression** (`lz4`/`zstd` — network and disk win, broker CPU cost is small).
Sync-send-per-message (`await` each send) caps you at RTT rate — batch and use the callbacks
(the app-stack files' async-send rules).

## Consumer throughput

- Parallelism = partitions (consumer groups) — sizing lives in messaging-queues.md; share groups
  lift the cap for queue-shaped loads (4.3 added tuning configs for them).
- `fetch.min.bytes`/`max.poll.records` trade latency vs efficiency; slow *processing* (the usual
  culprit) wants worker pools per the app-stack file, not fetch tuning.
- The 4.x rebalance protocol (KIP-848) already removed most stop-the-world rebalance pain — if
  you see long rebalances, check for a client stuck on the classic protocol (deprecated in 4.3).

## Broker & storage

- Kafka is sequential-I/O + page-cache — **don't starve brokers of RAM** (the page cache IS the
  read path for recent data); fast disks for logs; controllers get low-latency disks
  (foundations.md).
- **Tiered storage** (production-usable across 4.x; safer/faster in 4.3) moves old segments to
  object storage — long retention without giant broker disks, faster broker recovery/scaling.
  Reads of tiered data are slower — it's for retention/replay economics, not the hot path.
- **Broker cordoning** (4.3) for safe decommission/rebalance without partition churn surprises.
- Partition count per broker has overhead — thousands of mostly-idle partitions cost metadata,
  leader elections, and recovery time (the anti-sprawl rule in messaging-queues.md).

## Anti-patterns

- Benchmarking with `acks=0`/RF-1 then shipping RF-3 and wondering where the numbers went.
- Compression off "for CPU" (you're trading cheap CPU for expensive network/disk).
- Alerting on instantaneous lag spikes instead of lag trend; no under-min-ISR alert at all.
- Fixing slow consumers with more partitions instead of profiling the handler.
