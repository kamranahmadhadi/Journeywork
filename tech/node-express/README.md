# Node.js + Express — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete backend guidance supplementing the generic skills in `skills/`. Each file matches the
skill of the same area; read the generic SKILL.md first.

**Baseline: current stable / LTS-preferred — verify at setup.** The versions in the middle column
are an illustrative **example (as of July 2026)**, not a pin — agents use the project's installed
versions or look up the current release (see the version policy above).

| Piece | Example (Jul 2026) | Notes |
|---|---|---|
| Node.js | 24 LTS | even majors are LTS; prod runs LTS only |
| Express | 5 | async errors auto-forward; new path syntax |
| MongoDB | 8 | current Node driver or Mongoose major — pick one |
| Apache Kafka (optional) | 4 | KRaft-only; client: @confluentinc/kafka-javascript (KafkaJS is unmaintained) — broker side in `tech/kafka/` |

**Redis is deliberately not baked in** — many services don't need it. When the project runs Redis
(cache/sessions/queues), add `tech/redis/` (`--stack node-express,redis`): server side, caching
patterns, and node-redis client wiring all live there; files here only point to it.

UI-only areas (ui-design-system, accessibility, animations, navigation, forms, i18n, push) have no
files here — this is a backend stack; those skills simply don't apply or apply via the API surface.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | Node LTS pinning, Express semantics, zod'd env at boot, compose for local infra |
| architecture-patterns.md | architecture-patterns | routes→controller→service→repository, app/server split, DI over module singletons |
| networking-api.md | networking-api | Express path changes, zod validation middleware, one error envelope, OpenAPI contract, undici outbound |
| authentication.md | authentication | shared-store sessions vs revocable JWT, argon2id, rate-limited auth, openid-client |
| persistence-storage.md | persistence-storage | Mongo replica-set + migrate-mongo + indexes-as-code; optional-Redis client rules |
| data-fetching.md | data-fetching | repositories with projections/$in, cursor pagination; cache-aside via tech/redis when used |
| messaging-queues.md | messaging-queues | Kafka KRaft, Confluent JS client, partition keys, DLQ, outbox via Mongo, BullMQ for jobs |
| realtime-sockets.md | realtime-sockets | Socket.IO scaling adapters + sticky sessions, handshake auth, snapshot-on-join |
| testing.md | testing | supertest-on-app, Testcontainers for the project's real dependencies, per-endpoint coverage matrix |
| performance.md | performance | event-loop delay as the core metric, never-block rules, indexes→cache→scale-out order |
| observability.md | performance / ci-cd-release (cross-cutting) | pino structured logs, prom-client RED metrics, OpenTelemetry tracing, livez/readyz split |
| security.md | security | NoSQL-operator injection, BOLA/mass-assignment, ReDoS, pino redaction, supply chain |
| ci-cd-release.md | ci-cd-release | multi-stage non-root Docker, healthz/readyz split, SIGTERM drain order, migrations-as-deploy-step |
| code-quality.md | code-quality | no-floating-promises as the headline rule, zod-inferred DTOs everywhere, pino not console |
| legacy-onboarding.md | legacy-onboarding | even-LTS Node hops, Express 4→5 codemod + route audit, dead-dependency list |
