# Testing (Java + Spring Boot)

> **Spring Boot supplement** to `skills/testing/SKILL.md`. Read the generic skill first.
> Baseline: JUnit 5, Spring Boot test slices, Testcontainers.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pyramid, Spring edition

- **Unit**: services and pure domain with plain JUnit 5 + Mockito (constructor injection makes
  this trivial — no Spring context, milliseconds per test). Most tests live here.
- **Slice tests** (a Spring context, but only a slice of it):
  - `@WebMvcTest(OrderController.class)` + `MockMvc` — controller + advice + validation +
    security config, services mocked. This is where the error contract and status codes are proven.
  - `@DataJpaTest` — repositories + entities against a real database (below), not H2.
- **Integration**: `@SpringBootTest` + **Testcontainers** for the full wiring on critical flows.
- **The context-caching rule**: Spring caches application contexts across test classes with
  identical configuration — keep test configs uniform (shared base classes, no gratuitous
  `@MockitoBean`/property tweaks per class) or the suite pays a context-restart per variation and
  CI time explodes.

## Testcontainers is first-class in Boot

- `@ServiceConnection` on a container field wires connection properties automatically — no
  URL-juggling `@DynamicPropertySource` for the common cases (Postgres, Mongo, Redis, Kafka).
- **Test against the real database, not H2** — H2's dialect lies about exactly the SQL edge cases
  (locking, JSON columns, upserts) that bite in production. Reuse one container per suite
  (static/singleton pattern) for speed.
- Local dev bonus: `spring-boot-testcontainers` + a `TestApplication` runner can boot the app
  against containers (`./gradlew bootTestRun`).

## What to cover per endpoint (same matrix as every backend)

Happy path; each validation failure → 400 Problem Detail with field errors; 401/403 (test method
security with `@WithMockUser`/JWT post-processors); 404; and the 500 envelope leaking no
internals. For Kafka: produce → assert handler side effect with Awaitility (bounded polling),
never `Thread.sleep`.

## Determinism

Inject `Clock` (`Clock.fixed` in tests) — never `LocalDateTime.now()` inside logic; Awaitility for
async assertions; unique topics/consumer groups per test class; `@Transactional` test rollback
only where it doesn't fight async listeners (it usually does — prefer cleanup).

## Anti-patterns

- `@SpringBootTest` for everything (minutes-long suite; slices exist).
- H2-passes-production-fails; mocking repositories in "integration" tests.
- `@MockitoBean` sprinkled per test class (context cache misses — the hidden CI tax).
- `Thread.sleep` around Kafka/async assertions.
