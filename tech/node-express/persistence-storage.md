# Persistence & Storage (Node.js — MongoDB)

> **Node/Express supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill
> first. Baseline: current stable MongoDB (current Node driver / Mongoose major).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## MongoDB — the system of record

- **Server**: pin the **current major line** for self-managed deployments (verify the current major at setup —
  rapid releases like 8.1–8.3 ship to Atlas; self-hosted production tracks the major). Run a
  **replica set even single-node** — transactions and change streams require it.
- **Client**: pick ONE and record it — **Mongoose 9** (schemas, middleware, sane defaults) or the
  raw **`mongodb` driver 7.x** + zod validation at the repository boundary (more control, no
  ODM magic). Don't mix both in one codebase.
- **Indexes are code**: declare them in migrations, not `autoIndex` (turn `autoIndex` off in
  production — index builds on boot are an outage). Every query a repository ships has a supporting
  index; verify with `.explain()` (see performance.md).
- **Migrations**: `migrate-mongo` scripts, run as a deploy step (see ci-cd-release.md). Version
  document shapes (a `schemaVersion` field) and migrate lazily or by script — assume old-shape
  documents forever.
- Wrap access in repositories (see architecture-patterns.md); multi-document invariants use
  transactions sparingly — prefer designing the document boundary so one document = one invariant.

## If the project uses Redis (optional — not every service needs it)

Server-side guidance (eviction, durability, ACLs) lives in `tech/redis/`; add that folder when the
project runs Redis. Client side here: **node-redis 6.x**, one DI-injected client with timeouts and
a reconnect strategy; every key namespaced (`app:feature:entity:id`) and TTL'd; access wrapped
behind an interface like every store. Typical uses: cache-aside (`tech/redis/data-fetching.md`),
session store (authentication.md), rate limiting, best-effort locks (design idempotent work rather
than trusting a perfect cross-instance lock).

## Anti-patterns

- Mongoose *and* raw driver mixed; queries scattered outside repositories.
- Skipping the replica set locally, then hitting "transactions not supported" in staging.
- `skip/limit` pagination on large collections (cursor/range pagination — see data-fetching.md).
