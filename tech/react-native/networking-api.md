# Networking / API Layer (React Native)

> **React Native supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Structure

One API-client module in `data/` is the only thing that talks to the network. Built-in `fetch` is
fine (RN 0.86's networking layer handles very large responses without OOM, and WebSocket preserves
Cookie headers); `axios` or `ky` are acceptable if you want interceptors out of the box. TanStack
Query calls this client — components never do.

## Standards

- **Parse at the boundary with zod**: every response goes through `Schema.parse()` (or
  `safeParse` + normalized error). The inferred type is your DTO type — one source of truth.
- **Normalized error union**:
  `type ApiError = { kind: 'network' } | { kind: 'http'; status: number } | { kind: 'parse' } | { kind: 'unauthorized' }`
  — built in one place, handled uniformly in UI.
- **Timeouts**: `fetch` has none by default — use `AbortSignal.timeout(ms)` on every request.
- **Auth**: attach the token in the client; on 401 run a **single-flight refresh** — one shared
  refresh promise that concurrent 401s await, then replay. Hand-rolled parallel refreshes are the
  classic RN logout-storm bug.
- Add a request-id header for tracing where the backend supports it.

## Logging

Log method, path, status, duration — never tokens, auth headers, or PII bodies. Gate network
logging behind `__DEV__`; production bundles strip it (see code-quality.md babel console strip).

## Gotchas

- Android emulator reaches the host machine at `10.0.2.2`, not `localhost`.
- Android release builds block cleartext HTTP by default — local dev against plain-http servers
  needs an explicit debug-only `networkSecurityConfig`; never ship one.
- Self-signed certs fail on device; use a real cert or platform trust config in dev only.

## Anti-patterns

- `fetch` calls scattered through components/hooks instead of the one client.
- Trusting `response.json()` shape without zod parsing.
- Interceptor-based refresh without single-flight (thundering herd on token expiry).
