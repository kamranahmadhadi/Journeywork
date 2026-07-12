# Legacy Onboarding & Upgrades (Node.js + Express backend)

> **Node/Express supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline target: current Node LTS, current stable Express.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The compatibility matrix

Node major ↔ `@types/node` ↔ native/addon dependencies (anything with node-gyp, and librdkafka-based
Kafka clients) ↔ TS target ↔ client-library minimums (node-redis 6 needs Node 20+; check Mongoose/
driver engines). Node's rule: **even majors are LTS** — production hops even-to-even (18 → 20 → 22
→ 24); odd majors are for testing the future, not running it.

## Audit points specific to legacy Node/Express

- **Express 4 vs 5**: still the biggest fork in the road. Signs of 4-era code that needs work:
  `wrapAsync`/`express-async-errors` wrappers, wildcard `*` / optional `/:id?` / regex-string
  routes, `app.del()`, `res.sendfile()`, `req.param()`, body-parser as a separate import with old
  options.
- **CJS vs ESM**: `require()` everywhere means a migration decision — Node 24 also supports
  `require(esm)`, which eases interop, but pick a direction and record it.
- **Callback-era patterns**: callback pyramids, promisify wrappers, `.then` chains — modernize
  opportunistically, not as a big bang.
- **Dead/risky dependencies**: `request` (dead → fetch/undici), `moment` (→ Intl/date-fns),
  **KafkaJS** (unmaintained → `@confluentinc/kafka-javascript`), old `mongoose` majors, `MemoryStore`
  sessions in prod, `body-parser` (built into Express now).
- **The three production behaviors** (health split, SIGTERM draining, migrations as deploy step —
  ci-cd-release.md): legacy services usually have none; their absence is a top audit finding.

## Upgrade sequencing

1. Green build + test suite + a load-test baseline first (autocannon numbers to compare against).
2. **Node first, even-major by even-major** — `engines` + CI + Docker base together; run the suite
   and the baseline at each stop. Address deprecation warnings as they surface (`--pending-deprecation`).
3. **Express 4 → 5** as its own change: `npx @expressjs/codemod upgrade`, then hand-audit the
   route-path table (the codemod can't infer every wildcard's intent) and delete async-wrapper
   hacks. Behavior, not features, in this PR.
4. Client libraries one at a time (Mongoose majors have per-step migration guides — don't skip
   majors; node-redis v4→v5→v6; KafkaJS → Confluent client via its migration guide).
5. Then adopt the standards here incrementally (zod boundaries, layered architecture) per the
   generic skill's "improve incrementally".

## Anti-patterns

- Upgrading Node and Express and Mongoose in one PR ("it compiled").
- Skipping LTS hops (18 → 24 directly) with native addons in the tree.
- Treating the Express 5 codemod output as done without auditing route patterns.
- Porting the `wrapAsync` habit into Express 5 code (it's dead weight now).
