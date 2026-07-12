# Legacy Onboarding & Upgrades (Redis)

> **Redis supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline target: current stable Redis.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## First questions for an existing estate

- **Which server, exactly?** Redis 6/7.x, Redis 8.x, **Valkey** (the Linux Foundation fork), or a
  cloud "Redis-compatible" (ElastiCache/MemoryDB/Dragonfly/etc.)? They diverge in features and
  license: pre-8 servers lack the in-core JSON/Query Engine/probabilistic structures (those were
  separate Stack modules); Valkey tracks classic commands but not Redis 8's new types. Guidance
  and client feature use must match the actual server — the toolkit version policy, applied hard.
- **License context** (for self-distributed products): 7.4 was the license-change point; 8.0
  restored an open-source option (tri-license incl. AGPLv3). Check fit once, record it.

## The audit list (what grown-from-a-cache estates get wrong)

- **No `maxmemory` / default eviction** — the top finding; see foundations.md for role-matched
  policy.
- **Mixed roles in one instance** (cache + sessions + queues) with one eviction policy that's
  wrong for two of them.
- **Durability posture unknown**: persistence off (or AOF on) without anyone having decided;
  failover loss window never discussed (persistence-storage.md).
- **Security posture**: shared password (pre-ACL style), no TLS across hosts, exposure wider than
  the app subnet (security.md).
- **Performance debt**: `KEYS` in code paths, big keys, no TTLs on "temporary" data from years
  ago, hit rate never measured (performance.md).
- **Client debt** in the apps: ancient client majors (node-redis v3/ioredis-only era, old
  lettuce), no timeouts, single unpooled connections — route to the app stack's files.

Write findings into `docs/audit.md` (generic skill); sequence: security exposure → durability
posture → eviction/roles → performance hygiene.

## Upgrading

- Redis majors are conservative about breaking changes; the standard path is
  **replica-based**: bring up new-version replicas of the old primary, let them sync, fail over,
  retire the old — near-zero downtime, and it doubles as the migration path off a fork/managed
  variant (RDB/replication compatibility permitting; verify for the specific pair).
- Upgrade one major at a time when crossing several (6 → 7 → 8), reading each version's breaking
  notes; test eviction/persistence/ACL configs against the new defaults — defaults move.
- After landing on 8.x: re-measure performance assumptions (the 8.x line changed the numbers) and
  only then consider consolidating sidecar systems (a bolted-on search or JSON store) into the
  now-in-core capabilities where scale fits.

## Anti-patterns

- Assuming "Redis-compatible" means Redis 8 feature parity.
- Upgrading the server and the client libraries and the eviction policy in one change.
- Leaving the "temporary" no-TTL keyspace of 2023 in place because nothing has crashed yet.
