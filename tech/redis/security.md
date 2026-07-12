# Security (Redis)

> **Redis supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable Redis.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The blunt truth: Redis assumes a trusted network

An exposed Redis is one of the internet's most-scanned, fastest-compromised services (open
instances get cryptominers within hours — historically via config-rewrite and module tricks).
The controls, in order:

- **Never internet-reachable.** Private network/VPC only; `bind` to private interfaces;
  **protected-mode stays on** (it's the guard rail that blocks passwordless remote access).
  App → Redis, same trust zone; anything else goes through your API.
- **Authentication: ACLs** (Redis 6+): named users with command and key-pattern scopes — the
  app user gets `+@read +@write ~app:*`, not `+@all ~*`; a separate admin user holds
  `@admin`/`@dangerous` commands; the legacy default user gets disabled or locked down. One
  shared god-password is the Redis equivalent of the shared Kafka principal (same rule,
  `tech/kafka/security.md`).
- **TLS** on client and replication links when traffic crosses hosts you don't fully control —
  supported natively; managed services usually default to it.
- **Rename/disable is obsolete — scope instead**: old advice says `rename-command FLUSHALL`;
  ACL command categories do this properly per user.

## Data-level rules

- Same PII stance as every store: tokens/secrets that must survive belong in the app's secure
  storage story, not plaintext Redis values; sessions in Redis are fine — that's what TTLs and
  `noeviction` policy discipline are for (foundations.md).
- Values are opaque bytes to Redis — validation happens at the app boundary (the app-stack
  zod/Bean-Validation rules); anything read back from Redis is still untrusted input if another
  writer could have touched it (key-pattern-scoped ACLs shrink that writer set).
- **Lua scripts/functions execute with server privileges** — treat user input reaching script
  arguments like any injection surface; never build script source from user input.

## Operational hygiene

- Credentials from the secret manager, per-service users, rotation = `ACL SETUSER` + client
  reconnect (no restart needed).
- Audit surface: `ACL LOG` for auth/permission denials; alert on config-changing commands
  (`CONFIG SET`, `MODULE LOAD` should be admin-ACL-only and rare).
- Backups (RDB files) contain everything in plaintext — encrypt at rest, scope who can read them
  (same as a DB dump).

## Anti-patterns

- `bind 0.0.0.0` + protected-mode off "to make the connection work".
- One password shared by every service, with `+@all` (no attribution, no least privilege).
- Secrets in values with no TTL and world-readable RDB backups.
- Following pre-ACL (pre-6) hardening guides in 2026.
