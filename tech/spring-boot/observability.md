# Observability (Java + Spring Boot)

> **Spring Boot cross-cutting supplement.** There is no single "observability" generic skill —
> this consolidates the three pillars (logs, metrics, traces) plus health signals for a production
> service, and sits alongside `performance` and `ci-cd-release`. Read those too. Baseline: current
> stable Spring Boot.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Actuator + Micrometer is the foundation

Add **`spring-boot-starter-actuator`**; Boot auto-configures **Micrometer** (metrics) and
**Micrometer Tracing** (traces) so the three pillars share context out of the box. **Expose
endpoints deliberately** — `management.endpoints.web.exposure.include=health,info,prometheus` only;
exposing everything on an open port is the classic breach (see `security.md`).

## Structured logging (SLF4J + Logback)

- SLF4J over **Logback** (the Boot default) — never `System.out`. Emit **JSON** via Boot's
  structured-logging support (`logging.structured.format.console`) or `logstash-logback-encoder`,
  to **stdout** (a collector ships it).
- Correlation is automatic: Micrometer Tracing puts **`traceId`/`spanId` into the MDC**, so every
  log line joins its trace with no manual filter. Add business keys to the MDC as needed.

## Metrics (Micrometer → Prometheus)

- Add **`micrometer-registry-prometheus`**; scrape **`/actuator/prometheus`**. JVM, GC, HikariCP,
  and **`http.server.requests`** timers come for free — the request timer is tagged by *templated*
  `uri` (`/users/{id}`), which keeps cardinality bounded.
- Add domain metrics with `@Timed`, `Counter`, `Gauge`. **Tag hygiene:** never tag with a user id or
  raw path — unbounded tags overwhelm the registry. Enable percentiles/SLO buckets via properties.

## Distributed tracing (Micrometer Tracing)

- **Micrometer Tracing** (the successor to Spring Cloud Sleuth) with the OpenTelemetry bridge
  (**`micrometer-tracing-bridge-otel`**) + an **OTLP** exporter (or Brave/Zipkin). Context
  auto-propagates across `RestClient`/`WebClient`, `@Async`, and Kafka listeners.
- Set the sample rate (`management.tracing.sampling.probability`) deliberately — 1.0 in dev, a
  fraction in prod. Trace↔log correlation is automatic via the MDC (above).

## Health & readiness (built-in groups)

Actuator ships Kubernetes-ready **liveness/readiness groups**: **`/actuator/health/liveness`**
(process up — no dependency checks, or a slow DB triggers restart loops) and
**`/actuator/health/readiness`** (dependencies reachable). Enable with
`management.endpoint.health.probes.enabled=true`; add custom `HealthIndicator` beans for real
dependencies. During **graceful shutdown** (`server.shutdown=graceful`) readiness flips out
automatically so traffic drains — the full drain story is in `ci-cd-release.md`.

## Anti-patterns

- `management.endpoints.web.exposure.include=*` reachable off-cluster — the classic Actuator breach.
- `System.out.println` logging; unstructured logs; writing files instead of stdout.
- High-cardinality Micrometer tags (user id, raw path) — untemplated `uri` tags do this silently.
- A **liveness** probe wired to database health — one slow query restarts every replica.
- Hand-rolled MDC/trace filters instead of Micrometer Tracing's automatic propagation.

## Checklist

- [ ] Actuator + Micrometer wired; only `health,info,prometheus` exposed (rest secured)
- [ ] Structured logs to stdout with automatic `traceId`/`spanId` in the MDC
- [ ] `/actuator/prometheus` scraped; `http.server.requests` + JVM metrics; tags bounded (templated `uri`)
- [ ] Liveness/readiness groups enabled + graceful shutdown; probes wired to Kubernetes
