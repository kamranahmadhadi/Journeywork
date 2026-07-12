# Networking / API Layer (React, web)

> **React (web) supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Structure

One API-client module in `data/` — a thin typed wrapper over `fetch` (or `ky` for interceptor
ergonomics; axios adds little on modern fetch). TanStack Query hooks / loaders / server actions
call it; components never do. In RSC apps the client runs server-side too — keep it isomorphic or
split server/client variants deliberately.

## Standards

- **zod at the boundary**: every response through `Schema.parse()`; the inferred type is the DTO
  type. `res.ok` is not validation — a 200 with the wrong shape should fail loudly here, not three
  components later.
- **Normalized error union** built in one place:
  `type ApiError = { kind: 'network' } | { kind: 'http'; status: number } | { kind: 'parse' } | { kind: 'unauthorized' }`.
  Remember `fetch` **does not reject on 4xx/5xx** — only on network failure; map both into the union.
- **Timeouts**: none by default — `AbortSignal.timeout(ms)` on every request; pass through
  TanStack Query's `signal` so unmount/refetch actually cancels in-flight requests.
- **Auth**: with httpOnly-cookie sessions (the default — see authentication.md) send
  `credentials: 'include'` and handle 401 → single-flight session refresh → replay; one shared
  refresh promise, not one per failing request.
- Request-id header for tracing where the backend supports it.

## CORS (the web-only gotcha class)

CORS errors are a **server configuration** issue — fix the API's allowed origins/credentials
headers; never "fix" with `no-cors` (it silently gives you opaque, unreadable responses). Dev
proxies (Vite `server.proxy`) sidestep it locally; production needs real CORS or a same-origin BFF.

## Logging

Log method/path/status/duration to your telemetry — never tokens or PII bodies. Anything logged
client-side is visible to the user and their extensions; treat browser logs as public.

## Anti-patterns

- `fetch` scattered through components/effects instead of the one client.
- Treating a resolved `fetch` as success without checking `res.ok`.
- Tokens hand-attached from JS-readable storage (see authentication.md — cookies exist for this).
