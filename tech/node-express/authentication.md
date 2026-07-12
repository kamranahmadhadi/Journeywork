# Authentication (Node.js + Express backend)

> **Node/Express supplement** to `skills/authentication/SKILL.md`. Read the generic skill first —
> here you're the server *issuing* sessions, not storing them. Baseline: current stable Express.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Session model — pick deliberately

- **Server-side sessions (default for browser clients)**: `express-session` over a **shared
  store** — multi-instance deployments need one: connect-redis if the project runs Redis
  (`tech/redis/`), else connect-mongo over the existing MongoDB. Cookie: `httpOnly`, `secure`,
  `sameSite: 'lax'` (or `strict`), rolling expiry. Instant logout/revocation is the killer feature.
- **Stateless JWT (for APIs serving non-browser clients / horizontal fan-out)**: short-lived access
  token (minutes) + **rotating refresh token stored server-side** (a TTL'd store — Redis or a
  Mongo TTL-indexed collection — keyed by token id) so refresh can be revoked and reuse detected.
  A JWT you can't revoke for 24h is an incident amplifier.
- Verifying third-party JWTs (an IdP): use `jose`, validate `iss`/`aud`/`exp`/`alg` against a
  **cached JWKS** — never `algorithms: ['none']`, never decode-without-verify.

## Passwords & credentials

- Hash with **argon2id** (or bcrypt with adequate cost) — never SHA-anything, never homegrown.
- Rate-limit login/refresh/reset per IP *and* per account (`rate-limiter-flexible` — Redis-backed
  when present, else its Mongo/memory backends); constant-ish responses for "wrong password" vs
  "no such user".
- Password reset tokens: single-use, short TTL, stored hashed (any TTL store — Redis, or a Mongo
  TTL index).

## OAuth / OIDC (as a client to Google/GitHub/your IdP)

Authorization Code + PKCE via **openid-client** (or Passport strategies if already in the stack);
the code exchange and token storage happen here server-side — browser gets only your session
cookie. Validate `state`/`nonce`; zod-parse the callback params.

## Middleware discipline

One `requireAuth` middleware resolves the session/token into a typed `user` on the request context
— handlers read it, they never re-parse tokens. Authorization (roles/ownership) is checked in the
**service layer** per operation, not just at the route gate.

## Anti-patterns

- JWTs with week-long expiry and no revocation path.
- Sessions in MemoryStore in production (leaks, single-instance only — shared stores exist for this).
- Secrets/keys in the repo; signing keys that never rotate.
- Auth checks only at the router while service methods trust their callers.
