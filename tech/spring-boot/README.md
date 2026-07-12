# Java + Spring Boot — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete backend guidance supplementing the generic skills in `skills/`. Each file matches the
skill of the same area; read the generic SKILL.md first. Composes with the infrastructure folders:
a production service is typically `--stack spring-boot,docker,kubernetes`.

**Baseline: current stable / LTS-preferred — verify at setup.** The versions in the middle column
are an illustrative **example (as of July 2026)**, not a pin — agents use the project's installed
versions or look up the current release (see the version policy above).

| Piece | Example (Jul 2026) | Notes |
|---|---|---|
| Java | 25 LTS | LTS line: 17 → 21 → 25; pin via build toolchain |
| Spring Boot | 4 | no LTS — each minor gets ~12 months OSS support; the BOM owns all Spring versions |
| Spring Framework | 7 | Jakarta EE 11, JSpecify nullness, first-class API versioning |
| Spring Security | 7 | lambda DSL only |

UI-only areas have no files here (backend stack — same scoping as node-express). Databases are
covered through the Spring Data lens; Kafka client-side through spring-kafka. **Kafka and Redis
are optional per project** — their server/broker guidance lives in `tech/kafka/` and `tech/redis/`
(add `--stack spring-boot,kafka,redis` as the project needs); files here only point to them.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | toolchain-pinned Java LTS, starters + BOM discipline, validated @ConfigurationProperties, virtual threads on |
| architecture-patterns.md | architecture-patterns | package-by-feature + ArchUnit, constructor injection only, @Transactional at services, pure domain without annotations |
| networking-api.md | networking-api | record DTOs + Bean Validation, one ProblemDetail advice (RFC 9457), RestClient/@HttpExchange, Resilience4j |
| authentication.md | authentication | SecurityFilterChain lambda DSL, resource-server over hand-rolled JWT filters, method security for BOLA |
| persistence-storage.md | persistence-storage | JPA vs JDBC decision, Flyway + ddl-auto:validate, expand/contract migrations, open-in-view off |
| data-fetching.md | data-fetching | N+1 discipline (projections/EntityGraph/query-count tests), Pageable, @Cacheable with per-cache TTLs |
| messaging-queues.md | messaging-queues | spring-kafka, ErrorHandlingDeserializer + @RetryableTopic/DLT, type-mapping allowlists, outbox |
| realtime-sockets.md | realtime-sockets | SSE vs STOMP WebSocket, broker relay for multi-instance, handshake auth via the filter chain |
| testing.md | testing | slice tests + context-cache discipline, Testcontainers @ServiceConnection, real DB not H2, Awaitility |
| performance.md | performance | Micrometer/JFR first, virtual threads + Hikari sizing, N+1 before cache, MaxRAMPercentage in containers |
| observability.md | performance / ci-cd-release (cross-cutting) | Actuator + Micrometer, structured logs w/ auto traceId in MDC, /actuator/prometheus, liveness/readiness groups |
| security.md | security | actuator exposure (the classic breach), mass assignment via DTO rule, deserialization allowlists, SpEL/query injection |
| ci-cd-release.md | ci-cd-release | bootBuildImage vs layered jars, built-in liveness/readiness groups, graceful shutdown default, Flyway as deploy step |
| code-quality.md | code-quality | Spotless + Error Prone + NullAway/JSpecify, records/sealed-switch idioms, the Lombok decision, ./gradlew check |
| legacy-onboarding.md | legacy-onboarding | OpenRewrite-driven hops, the 2.7→3.0 Jakarta cliff, one-minor-at-a-time, EOL-minor risk framing |
