# Architecture Patterns (Node.js + Express backend)

> **Node/Express supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill
> first. Baseline: current stable Express, TypeScript, ESM.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Feature-first layout

```
src/
  app.ts          builds the Express app (middleware, routes, error handler) — no listen()
  server.ts       entrypoint: config, connections, listen, graceful shutdown
  feature/        <feature>/{routes, controller, service, repository, schemas}
  core/           result/error types, zod helpers, pure utils (no express/db imports)
  domain/         shared models + pure business logic
  data/           db/broker clients (mongo — plus kafka/redis if used), outbox, shared repositories
  middleware/     auth, validation, request-id, error handler
```

## The layer rule (why: testable business logic, swappable I/O)

**routes → controller → service → repository**, dependencies pointing right-to-left only:

- **Routes** declare paths + wire middleware; zero logic.
- **Controllers** are thin HTTP adapters: parse/validate (zod), call the service, map result →
  status/envelope. No business rules, no DB access.
- **Services** hold the business logic — plain TS, no `req`/`res`, no Express imports. This is the
  layer unit tests target.
- **Repositories** own data access (Mongo queries — and cache reads, if a cache tier exists) behind interfaces the service
  consumes — swap a fake in tests, the real one in `server.ts`.

Wire dependencies by **constructor/factory injection** (plain functions or a light container like
awilix) — services receive repositories; nothing imports a live DB client from module scope except
`data/`.

## Boundary rules

- `domain/` and `core/` import neither Express nor any client library.
- Features don't import each other's internals — cross-feature calls go through the other feature's
  service interface (or an event, see messaging-queues.md).
- One error-handling middleware at the end owns HTTP error mapping (see networking-api.md);
  services throw/return typed errors, never touch `res`.

## Anti-patterns

- Business logic in route handlers (`app.post('/', async (req,res) => { 200 lines })`).
- `req`/`res` passed down into services (welds logic to HTTP; untestable).
- Module-scope singletons (`export const db = await connect()`) instead of injected clients —
  breaks tests and forces import-order magic.
- A `utils/` dumping ground; circular imports between features.
