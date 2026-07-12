# Authentication (Java + Spring Boot)

> **Spring Boot supplement** to `skills/authentication/SKILL.md`. Read the generic skill first.
> Baseline: current stable Spring Security (lambda DSL only — `WebSecurityConfigurerAdapter` died in 5.7).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The shape: one SecurityFilterChain per concern

Security config is a `SecurityFilterChain` bean using the **lambda DSL**: stateless API chain
(JWT resource server, CSRF disabled *because* stateless) and, if you serve browsers with sessions,
a separate session-based chain — don't blend the models in one chain. Default stance:
`anyRequest().authenticated()` with explicit permit-lists for `/actuator/health/**` and docs —
never `permitAll` by default with ad-hoc locks.

## Resource server (the common API case)

- `spring-boot-starter-oauth2-resource-server` + `issuer-uri` config: JWKS fetching/caching and
  `iss`/`exp`/signature validation come managed — **don't hand-roll JWT parsing with a JWT
  library in a filter**; that's how `alg`-confusion and skipped-validation bugs ship. Validate
  `aud` explicitly (it's the one check not on by default).
- Map claims → authorities with a `JwtAuthenticationConverter`; authorization then uses roles/
  scopes uniformly.
- **Method security is the real gate**: `@EnableMethodSecurity` +
  `@PreAuthorize("hasRole('ADMIN') or #order.ownerId == authentication.name")` on service methods —
  object-level checks (BOLA — security.md) live here, not in URL patterns alone.

## Issuing/consuming logins yourself

- Sessions: Spring Session over a shared store for multi-instance — Redis if the project runs it
  (`tech/redis/`), else the JDBC/Mongo module; cookie `httpOnly`/`secure`/`SameSite`; keep CSRF
  **on** for session chains.
- Passwords: `PasswordEncoder` = `DelegatingPasswordEncoder` (bcrypt/argon2) — never a raw hash;
  rate-limit auth endpoints (Resilience4j RateLimiter or Redis-backed).
- OAuth2 login as a client: `spring-boot-starter-oauth2-client` handles the Authorization Code +
  PKCE dance; don't implement redirects/state by hand.
- If you're the token issuer for other services: **Spring Authorization Server**, not a homegrown
  JWT mint.

## Anti-patterns

- A custom `OncePerRequestFilter` doing JWT parsing next to a perfectly good resource-server starter.
- CSRF disabled on session-based endpoints "because the frontend team asked".
- URL-pattern authorization only, with services trusting every authenticated caller (missing
  object-level checks).
- Secrets/signing keys in `application.yml`; tokens logged at DEBUG.
