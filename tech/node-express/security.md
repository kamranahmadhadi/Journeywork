# Security (Node.js + Express backend)

> **Node/Express supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable Express, OWASP API Security Top 10.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Baseline middleware & input

- **helmet** (security headers), strict **CORS** (explicit origin allowlist — never `*` with
  credentials), body-size limits, rate limiting on every public route (stricter on auth — see
  authentication.md).
- **zod-validate every input**: body, params, query, headers you rely on. This is also the NoSQL-
  injection defense — `{ "password": { "$ne": "" } }` in a login body is a classic Mongo auth
  bypass; a zod schema typed `z.string()` kills the operator-object attack class. Never feed raw
  request objects into Mongo query positions.
- **ReDoS**: user input never meets a hand-written complex regex on the event loop (it's a DoS —
  one crafted string pins the process; see performance.md). Validate length first; prefer
  linear-time validators.

## AuthZ discipline (the API Top 10 core)

- **Object-level checks per operation** (BOLA is the #1 API vulnerability): `GET /orders/:id`
  verifies the order *belongs to the caller*, not just that the caller is logged in — enforced in
  the service layer.
- **Mass assignment**: never spread `req.body` into a DB write — zod schemas allowlist exactly the
  writable fields (`.strict()`), so `{ "role": "admin" }` in an update body dies at validation.

## Secrets & supply chain

- Secrets from env/secret manager only, validated at boot (foundations.md); different per stage;
  rotatable. Never in the repo, never in logs.
- **Supply chain is a top Node risk**: lockfile committed, `npm audit` + Dependabot in CI,
  `--ignore-scripts` where feasible, pin publish tokens. One compromised transitive package runs
  with your process's secrets.

## Output & logging

- One error envelope; **no stack traces or driver errors in responses** (the error middleware in
  networking-api.md owns this).
- pino with a **redaction list** (`authorization`, `cookie`, `password`, tokens) — request logging
  must not become a credential store. Log authz denials and auth failures (with request-id) for
  detection.

## Anti-patterns

- `app.use(cors())` wide-open plus credentials.
- Building Mongo queries by spreading client JSON; `$where`/string-eval operators on user input.
- `JWT.verify` with algorithms unpinned, or trusting `alg` from the token header.
- Running as root in the container (see ci-cd-release.md); `npm audit` ignored for months.
