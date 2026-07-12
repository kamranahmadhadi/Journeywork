# Networking / API Layer (Node.js + Express backend)

> **Node/Express supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first —
> here the app is usually the *server*, so this file covers both the API you expose and the calls
> you make outbound. Baseline: current stable Express.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Building the API

- **Async handlers just work**: a rejected promise in any handler/middleware forwards to the error
  middleware automatically — write plain `async (req, res) => {}` and let errors propagate; no
  try/catch-per-route, no wrapper libraries.
- **Path syntax changed in 5** (path-to-regexp v8): named wildcards are required — `/files/*splat`
  not `/files/*`; optional segments are `{/:id}` not `/:id?`; **regex strings in paths are gone**.
  Most 4.x route tables need this audit (see legacy-onboarding.md).
- **Validate every input with zod** — body, params, query — via a small validation middleware per
  route that parses into typed objects (`req.query` is a read-only getter in 5; put parsed results
  on `res.locals` or a typed wrapper, don't mutate `req.query`).
- **One error envelope, one error middleware** (registered last): services throw typed errors
  (`AppError { code, status, message }`); the middleware maps them to
  `{ error: { code, message, requestId } }`. Unknown errors → 500 with a logged stack and a generic
  body — **never leak stack traces or internals in responses**.
- Every request gets a **request-id** (accept inbound header or generate) — attach it to the pino
  logger (`pino-http`) and the error envelope; it's how you correlate logs.
- Version the API in the path (`/v1/...`); paginate list endpoints (cursor-based, typed params);
  set body-size limits (`express.json({ limit })`).

## API contract (OpenAPI) — one source of truth

Publish and enforce an OpenAPI 3.1 contract; never hand-maintain a doc that drifts from the code.

- **Code-first (preferred here):** you already validate with zod, so derive the spec from those
  schemas with **`@asteasolutions/zod-to-openapi`** — one definition drives both request validation
  and the published docs, so they can't diverge. (`tsoa` is the decorator-based alternative.)
- **Spec-first:** author `openapi.yaml`, then enforce it at runtime with
  **`express-openapi-validator`** — it validates requests (and optionally responses) against the
  spec and rejects drift at the edge.
- Either way: serve **`swagger-ui-express`** on an internal/authenticated route (not public),
  version the spec with the API (`/v1`), **lint it in CI** (`spectral`), and **diff for breaking
  changes** on PRs (`oasdiff`).

## Outbound calls

Built-in `fetch` (undici). Same rules as any client: `AbortSignal.timeout(ms)` on every call
(no default timeout), zod-parse responses, normalized error union, retry idempotent GETs only with
backoff. For high-volume service-to-service traffic, a tuned undici `Agent`/pool beats default
fetch settings.

## Anti-patterns

- try/catch in every route (Express 5 made this noise) — or worse, swallowed errors.
- Trusting `req.body` shape because "our frontend sends it right" (see security.md).
- Handlers that never respond on some branch (request hangs until client timeout).
- 4.x path patterns (`*`, `/:id?`, regex strings) pasted into Express 5.
- A hand-written API doc that drifts from the zod schemas / real routes — generate or validate against one OpenAPI spec.
