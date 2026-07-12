# Redis — infrastructure supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Server-side Redis guidance supplementing the generic skills in `skills/`. **This is an
infrastructure folder**: it owns the server, data modeling, durability, caching patterns, and ops.
Redis is **optional per project** — the app-stack folders (node-express, spring-boot) only point
here; nothing in them assumes Redis exists. When a project runs Redis, install this folder
alongside the app stack (`python3 install.py --stack node-express,redis`) and read both together
(client-wiring notes per stack are in data-fetching.md here).

**Baseline: current stable Redis** — the former Stack modules are in core (JSON,
Redis Query Engine with vector search, time series, probabilistic structures, vector sets in
beta), major performance gains across the 8.x line, tri-license incl. AGPLv3 since 8.0. *Example,
as of July 2026 (illustrative, not a pin): Redis 8.* Valkey is
the protocol-compatible fork without the 8.x-native types — "which server, exactly" is the first
audit question.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | maxmemory + role-matched eviction as config #1, one-role-per-instance, deployment shapes, structure choice |
| persistence-storage.md | persistence-storage | the durability dial (none/RDB/AOF), async-replication loss window honesty, memory as capacity, TTL discipline |
| data-fetching.md | data-fetching | cache-aside with jittered TTLs, invalidate-by-delete, key versioning, per-stack client wiring |
| performance.md | performance | single command loop, O(N)/big-key/hot-key offenders, pipelining vs RTTs, SLOWLOG + hit-rate first |
| security.md | security | never internet-reachable, scoped ACLs over shared passwords, TLS, Lua injection surface |
| messaging-queues.md | messaging-queues | pub/sub vs Streams vs BullMQ by delivery guarantee, capped streams + XAUTOCLAIM, the Redis-vs-Kafka fork |
| legacy-onboarding.md | legacy-onboarding | which-server-exactly (8.x/7/Valkey/compatible), the grown-from-a-cache audit list, replica-based upgrades |
