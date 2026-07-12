# Authentication (React, web)

> **React (web) supplement** to `skills/authentication/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The web rule: sessions live in httpOnly cookies, not JS

- **Default architecture**: a BFF/server (your framework's server side, or the API) sets the
  session/refresh token in an **httpOnly, Secure, SameSite=Lax (or Strict) cookie**. JS never sees
  it — which is the point: XSS can't exfiltrate what JS can't read.
- `localStorage`/`sessionStorage`/JS-readable cookies for tokens is the classic web-auth mistake —
  one XSS and every user token walks out. If a third-party API forces bearer tokens in the browser,
  keep them in memory only, proxy through your BFF, and accept you've weakened the model knowingly.
- CSRF is the cookie model's tax: SameSite covers most of it; state-changing endpoints still get
  CSRF tokens or origin checks (framework middleware usually provides this — turn it on).

## OAuth / OIDC

Authorization Code + **PKCE**, with the code exchange happening **server-side** (BFF) so client
secrets and refresh tokens never reach the browser. Use the framework's ecosystem library
(Auth.js/NextAuth, or your IdP's server SDK) rather than hand-rolling; validate `state`/`nonce`
(the libraries do). The OAuth callback URL params are untrusted input — zod-parse.

## Session lifecycle

- 401 → single-flight refresh (one shared promise) → replay; refresh failure → clear session state
  and redirect to sign-in at the **route-guard level**, not per component.
- Client-side auth state (who's signed in, for rendering) is derived from a `/me` endpoint or
  server component — it's UX only. **Every server endpoint authorizes independently**; a hidden
  button is not security.
- Sign-out invalidates server-side (cookie clearing alone leaves the session valid if stolen).

## Anti-patterns

- JWTs in localStorage (XSS-readable) or long-lived bearer tokens in the browser at all.
- Client-only route guards protecting "private" data that the API serves to anyone authenticated-ish.
- Rolling your own crypto/session format instead of the framework's vetted session handling.
