# Networking / API Layer (Java + Spring Boot)

> **Spring Boot supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first —
> this covers both the API you expose (Spring MVC) and outbound calls. Baseline: current stable Spring Boot /
> matching Spring Framework.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Building the API (Spring MVC)

- **DTOs are records**, validated with **Bean Validation** (`@Valid @RequestBody CreateOrderRequest`,
  constraints on record components). Validation failures become 400s automatically — your error
  handler formats them (below). Never bind request bodies to entities (mass assignment —
  security.md).
- **One error contract: RFC 9457 Problem Details.** A single `@RestControllerAdvice` maps exceptions
  → `ProblemDetail` (typed service exceptions → status + code; `MethodArgumentNotValidException` →
  field errors; everything else → 500 with a logged stack and a generic body — no stack traces in
  responses). Framework support is built in (`ProblemDetail`, `spring.mvc.problemdetails.enabled`).
- **API versioning is first-class in Framework 7** — native version support in request mappings;
  pick path-based (`/v1/...`) or the new mechanism, one or the other, recorded in
  docs/architecture.md.
- Every request carries a **correlation id**: accept/generate via a filter, put it in MDC so all
  logs for a request line up, return it in the error body (Micrometer tracing does this properly).
- Pagination on list endpoints via `Pageable`/page DTOs (cap page size); request body size limits;
  OpenAPI docs generated from code with springdoc-openapi.

## Outbound calls

- **`RestClient`** is the standard synchronous client (fluent, works with virtual threads);
  **HTTP interfaces** (`@HttpExchange` on an interface + `RestClient` adapter) give typed clients
  without hand-written plumbing. `WebClient` only if you're genuinely reactive; `RestTemplate` is
  legacy — don't start anything on it.
- Configure per-client **connect/read timeouts** (defaults are not sane) and a shared connection
  pool; map downstream failures into your own error types at the client boundary — don't let a
  vendor's exception hierarchy propagate through your services.
- Retries/resilience via **Resilience4j** (retry idempotent calls only, circuit breakers on
  flaky dependencies) — declarative annotations, not hand-rolled loops.

## Anti-patterns

- Controllers returning entities, or `Map<String, Object>` responses (untyped contract).
- Per-endpoint try/catch formatting its own error JSON (the advice exists so this can't drift).
- `RestTemplate` in new code; clients with no timeouts (a hung dependency = a hung thread pool).
- Swallowing downstream error bodies (log the Problem Detail/status you received, redacted).
