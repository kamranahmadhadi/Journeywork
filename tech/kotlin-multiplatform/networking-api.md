
# Networking / API Layer (Ktor)

> **Kotlin Multiplatform (Compose) supplement** to `skills/networking-api/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Structure

A single Ktor `HttpClient` (configured in `data/`) is the only thing that talks to the network.
Repositories call it; ViewModels and composables never do. The platform engine is chosen via
`expect`/`actual`: **Darwin** on iOS, **OkHttp** (or `Android`) on Android.

## Standards (why: consistency + safety)

- **Plugins**: `ContentNegotiation(json)` (kotlinx.serialization), `Auth` (bearer + `refreshTokens`), `Logging` (redacted), `HttpRequestRetry`, `HttpTimeout`, a request-id header.
- **Typed at the boundary**: serialize/deserialize with `@Serializable` DTOs so bad data fails loudly, early. Use strict JSON (`ignoreUnknownKeys` deliberately, not blindly).
- **Normalized error model**: map every failure to a `sealed class ApiError { Network, Http(code), Serialization, Unauthorized, … }` so the UI handles them uniformly. Return `Result<T, ApiError>`.
- **Timeouts + retries**: set timeouts; retry idempotent GETs with backoff via `HttpRequestRetry`; never retry 4xx.

## Logging

Log method, path, status, duration. NEVER log tokens, auth headers, or PII bodies — configure the
`Logging` plugin's `sanitizeHeader`/filters to redact. Strip verbose logging in release builds.

## Anti-patterns

- A second `HttpClient` or raw socket calls scattered across features.
- Trusting response shapes without `@Serializable` parsing.
- Logging full headers/bodies (leaks secrets).

## Checklist

- [ ] Single Ktor client behind `data/`; platform engine via expect/actual
- [ ] Responses parsed with `@Serializable` DTOs
- [ ] Normalized sealed error model + `Result`
- [ ] Redacted logging, sane timeouts/retries
