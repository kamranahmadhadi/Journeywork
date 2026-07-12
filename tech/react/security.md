# Security (React, web)

> **React (web) supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable React, OWASP Top 10 / ASVS.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## XSS — the web's native threat

- JSX escapes by default — the holes are the escape hatches: **`dangerouslySetInnerHTML`** only on
  sanitized input (**DOMPurify**), never on anything user-influenced; user-supplied URLs validated
  for scheme (`javascript:` links in `href` are XSS); no user data into inline event strings or
  `eval`-family APIs.
- **CSP** as the backstop: nonce-based `script-src`, no `unsafe-inline` — a real CSP turns most
  injected-script bugs into blocked noise.
- The reason tokens live in httpOnly cookies (authentication.md): XSS can't read what JS can't.

## The client bundle is public

Everything shipped to the browser — `VITE_*`/`NEXT_PUBLIC_*` env vars, source maps, strings — is
readable. Secrets live server-side only. Client-side checks (hidden admin UI, disabled buttons,
route guards) are UX; **every server endpoint authorizes independently**.

## Server-side React surfaces (RSC apps)

- **Server actions are public HTTP endpoints** — zod-validate input and check authorization inside
  every action, exactly as you would an API route; never trust that "only my form calls this".
- `import 'server-only'` on secret-touching modules so a client import fails at build.
- Never pass secrets as props from server to client components (they serialize into the HTML/RSC
  payload).

## Standard web controls

- CSRF: SameSite cookies + framework CSRF protection on state-changing routes (see authentication.md).
- Security headers: CSP, `frame-ancestors` (clickjacking), `Referrer-Policy`, HSTS — set at the
  framework/edge config.
- **Supply chain**: lockfile committed, `npm audit`/Dependabot in CI, pin publish-capable CI
  tokens; a compromised transitive dep ships straight into your bundle.
- Validate all external input with zod: URL/search params, postMessage payloads (check `origin`),
  localStorage reads, webhook bodies.

## Anti-patterns

- `dangerouslySetInnerHTML` on API-served "trusted" HTML without sanitizing.
- JWTs in localStorage; API keys in client env vars.
- Authorization decided by what the UI renders instead of by the server per request.
