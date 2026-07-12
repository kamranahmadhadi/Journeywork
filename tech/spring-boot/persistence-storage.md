# Persistence & Storage (Java + Spring Boot)

> **Spring Boot supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill
> first. Baseline: current stable Spring Boot, Spring Data, Jakarta Persistence 3.2.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Choose the data access style deliberately

- **Spring Data JPA/Hibernate** — the default for relational CRUD-heavy domains; you buy ORM
  productivity and pay in lazy-loading/N+1 vigilance (data-fetching.md).
- **Spring Data JDBC or `JdbcClient`** — simpler mental model (no persistence context, no lazy
  proxies) for services that are query-shaped rather than object-graph-shaped. Legitimate default
  choice, not a downgrade.
- **Spring Data MongoDB** — same repository idioms over documents. (Redis, when the project runs
  it, is the cache/session tier only — see `tech/redis/`; never the system of record.)
- Pick per service, record it in docs/architecture.md; don't mix JPA and JDBC repositories over
  the same tables casually.

## Migrations are code: Flyway (or Liquibase)

- **Schema is owned by versioned migration scripts** (`V7__add_order_index.sql`), run by
  Flyway on startup in dev and **as a deploy step in production** (ci-cd-release.md).
- **`ddl-auto: validate` in production** — never `update`/`create`. Hibernate guessing schema
  changes at boot is an outage generator; `validate` catches drift between entities and reality.
- Migrations are backward-compatible with the previous app version (rolling deploys overlap —
  expand/contract pattern: add column → deploy code → backfill → drop old column later).

## Entity discipline (the JPA-specific traps)

- Entities stay **inside the feature package** — never serialized to JSON, never bound from
  requests (architecture-patterns.md). DTO records at every boundary.
- `equals`/`hashCode` on business key or id-when-set — not Lombok `@Data` on entities (breaks in
  collections with proxies); associations default **LAZY**; bidirectional relationships only when
  truly needed.
- **Connection pool (Hikari)**: size from measurement, not defaults-times-ten — pool exhaustion
  under virtual threads is a config smell (small pool + many virtual threads is fine; the pool is
  the real constraint).

## Anti-patterns

- `ddl-auto: update` in production; entities as API DTOs.
- `open-in-view: true` left on (it's on by default — **turn it off**; it hides lazy-loading
  problems until they're production latency).
- Repositories returning entities to controllers "just this once".
- Business logic in `@PrePersist`/`@PostLoad` callbacks.
