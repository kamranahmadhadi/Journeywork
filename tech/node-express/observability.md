# Observability (Node.js + Express backend)

> **Node/Express cross-cutting supplement.** There is no single "observability" generic skill —
> this consolidates the three pillars (logs, metrics, traces) plus health signals for a production
> service, and sits alongside `performance` and `ci-cd-release`. Read those too. Baseline: current
> stable Node LTS + Express.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Correlate everything

One request should be traceable across all three pillars. Generate/accept a **request-id** and run
an **`AsyncLocalStorage`** context so the id — and the OpenTelemetry **trace_id** — attach to every
log line, metric exemplar, and span for that request. Without correlation you have three disconnected
data sources and slow incidents.

## Structured logging (pino)

- **`pino`** for JSON logs, **`pino-http`** for automatic per-request logging with the request-id.
  One base logger; `logger.child({ requestId, traceId })` per request. Levels via env (`LOG_LEVEL`).
- **Redact secrets** with pino's `redact` (e.g. `authorization`, `password`, `*.token`, cookies) —
  a leaked bearer token in logs is a breach.
- **Log to stdout only** (12-factor); a collector ships it. Never write log files or use
  `console.log` (unstructured, unredacted, and it can block the event loop under load).

## Metrics (prom-client → Prometheus)

- **`prom-client`**: call `collectDefaultMetrics()` (event-loop lag, GC, heap, handles — the golden
  Node signals, see `performance.md`) plus a request **Histogram** (`http_request_duration_seconds`)
  and error **Counter**. Expose **`/metrics`** on an internal/authenticated route, not publicly.
- Think **RED** (Rate, Errors, Duration) per endpoint. **Bound label cardinality**: label with the
  *route pattern* (`/users/:id`), never the raw path or a user id — unbounded labels blow up the TSDB.

## Distributed tracing (OpenTelemetry)

- **`@opentelemetry/sdk-node`** + **`@opentelemetry/auto-instrumentations-node`** (http, express,
  mongodb, redis, kafka) exporting **OTLP** to a collector. **Start the SDK before importing the
  app** (`--import` / `-r`) so instrumentation patches modules first.
- Propagate **W3C `traceparent`** on outbound calls so traces span services; use parent-based +
  ratio **sampling** (tracing everything is expensive); inject `trace_id` into logs (above).

## Health & readiness (probes)

Split the two — collapsing them causes restart storms. **`/livez`** = process is up, **no dependency
checks** (a slow Mongo must not trigger a liveness kill loop). **`/readyz`** = dependencies (Mongo,
Redis, Kafka) reachable; failing it removes the pod from the load balancer without killing it. Wire
both to Kubernetes probes. Graceful-shutdown drain order lives in `ci-cd-release.md`.

## Anti-patterns

- `console.log` in production; logging secrets/PII; writing log files instead of stdout.
- High-cardinality metric labels (raw URL, user id, request id) — they melt Prometheus.
- A **liveness** probe that checks the database — one slow query restarts every replica at once.
- `/metrics` (or full traces with request bodies) exposed publicly.
- Sampling nothing (cost/noise) or everything with no head/tail strategy.
- Three uncorrelated tools — logs, metrics, traces that don't share a trace/request id.

## Checklist

- [ ] Structured JSON logs (pino) to stdout, secrets redacted, `requestId`+`traceId` on every line
- [ ] `/metrics` (internal) with default + RED HTTP metrics; labels bounded to route patterns
- [ ] OpenTelemetry tracing with `traceparent` propagation + trace↔log correlation + sampling
- [ ] Liveness (no deps) and readiness (deps) probes split and wired to Kubernetes
