---
name: networking-api
description: The HTTP/API networking layer for any app — a single typed client, validated responses, a normalized error model, retries, and redacted logging. Use when setting up or changing how the app talks to a backend. Consult whenever adding an endpoint or client behavior.
---

# Networking / API Layer

## Structure

A **single configured client instance** is the only thing that talks to the network. The data layer
calls it; state holders and UI components never do. Configure it once: base URL, auth, timeouts,
retry policy, logging.

## Standards (why: consistency + safety)

- **Typed at the boundary**: parse and validate every response into typed models (schema validation
  or typed serialization — zod, kotlinx.serialization, pydantic, serde, etc. per stack) so bad data
  fails loudly and early. Decide deliberately how unknown fields are treated.
- **Normalized error model**: map every failure to one closed error type —
  `Network | Http(code) | Parse | Unauthorized | …` — so the UI handles failures uniformly. Return a
  typed result, not raw exceptions leaking to the UI.
- **Auth**: attach tokens via client middleware/interceptor; refresh must be **single-flight** (one
  refresh in flight, concurrent requests wait and replay — no thundering herd).
- **Timeouts + retries**: set explicit timeouts; retry idempotent reads with backoff; never retry 4xx.
- Add a request-id header for tracing where the backend supports it.

## Logging

Log method, path, status, duration. NEVER log tokens, auth headers, or request/response bodies
containing PII — redact at the logger. Strip verbose network logging from release builds.

## Anti-patterns

- A second client instance or ad-hoc fetch calls scattered across features.
- Trusting response shapes without parsing/validation.
- Logging full headers/bodies (leaks secrets).
- Hand-rolled token refresh with no single-flight guarantee.

## Checklist

- [ ] Single client behind the data layer
- [ ] Responses parsed into typed models at the boundary
- [ ] Normalized closed error model + typed results
- [ ] Redacted logging, sane timeouts/retries; single-flight refresh

## Stack-specific notes

Everything above applies to any stack. Before building the client, check
`tech/<stack>/networking-api.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/networking-api.md`) and read it if it exists — it holds the stack's
client library, plugin wiring, and gotchas. Add new stack-specific lessons there, not here.
