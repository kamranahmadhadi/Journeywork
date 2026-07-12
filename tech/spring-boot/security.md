# Security (Java + Spring Boot)

> **Spring Boot supplement** to `skills/security/SKILL.md`. Read the generic skill first, plus
> authentication.md for the identity side. Baseline: current stable Spring Security, OWASP API Top 10.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The Spring-specific attack surface

- **Actuator exposure is the classic Boot breach**: `management.endpoints.web.exposure.include`
  must list exactly what's needed (`health`, maybe `prometheus` on an internal port) — an exposed
  `/actuator/env`, `/heapdump`, or `/loggers` is credential disclosure and RCE-adjacent. Put
  management on a **separate port** (`management.server.port`) reachable only inside the cluster,
  and health probes are the only thing the public chain permits.
- **Mass assignment**: request DTOs are records with exactly the writable fields — never bind
  request bodies to entities; `@JsonIgnore`/DTO separation for fields like `role` (same BOLA/mass-
  assignment pairing as every stack, enforced by the DTO rule in networking-api.md).
- **Deserialization**: never Java-serialize untrusted input; Kafka JSON deserializers use type
  allowlists (messaging-queues.md); Jackson polymorphic typing (`@JsonTypeInfo` with class names)
  on external input is a gadget-chain invitation.
- **SpEL and query injection**: no user input concatenated into `@Query` strings (bind
  parameters), SpEL expressions, or `Runtime.exec`. JPQL/criteria parameters are the JPA
  equivalent of the NoSQL-operator rule.

## Standard controls, Spring edition

- Object-level authorization via method security (`@PreAuthorize` with ownership checks) — the
  BOLA defense lives on service methods (authentication.md).
- Input validation with Bean Validation on every DTO (`@Valid` cascades); size limits
  (`spring.servlet.multipart.max-*`, Tomcat max post size).
- Security headers via Spring Security defaults (keep them); CORS from a single
  `CorsConfigurationSource` with explicit origins — never `*` with credentials.
- **Secrets**: env vars / config imports from a secret manager (Vault/K8s external secrets);
  never in `application.yml`, never in the fat jar. Rotate = restart, so config beans must not
  cache secrets in surprising places.
- **Logging**: Logback with a redaction/masking pattern for tokens/PII; correlation ids via MDC;
  no request/response body logging at INFO in production.

## Supply chain

Managed by the Boot BOM + Dependabot/Renovate; **OWASP Dependency-Check or Snyk in CI** gating on
criticals; the Boot version itself stays in OSS support (legacy-onboarding.md) — running an EOL
Boot minor means unpatched CVEs by definition.

## Anti-patterns

- `management.endpoints.web.exposure.include: '*'` (reachable heapdumps).
- Entities bound from JSON; `permitAll` sprawl accumulated during debugging.
- Hand-rolled crypto/JWT parsing beside maintained starters.
- An EOL Boot/Framework version pinned "because upgrades are risky" (see legacy-onboarding.md).
