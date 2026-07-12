# Project Foundations (Java + Spring Boot)

> **Spring Boot supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill
> first. **Baseline: current stable Spring Boot on its matching Spring Framework (Jakarta EE 11), current Java LTS**
> (17 remains the floor; 21/25 recommended for virtual threads). This is a backend app stack —
> it composes with `tech/docker/` and `tech/kubernetes/` for shipping.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **Current Java LTS** in production (LTS releases: 17 → 21 → 25). Pin it everywhere it's declared:
  the build file's toolchain block, CI, and the Docker base image — the Gradle/Maven **toolchain**
  feature is the single source of truth, not whatever JAVA_HOME happens to be.
- **Spring Boot**: note Boot has **no LTS** — every minor gets ~12 months of OSS support and
  a new minor ships every 6 months, so staying within one minor of current is an operational duty
  (see legacy-onboarding.md). The Boot version manages every Spring dependency version — never pin
  Spring artifacts individually alongside the Boot BOM.
- **Gradle (Kotlin DSL) or Maven** — either is fine; pick one and record it. The wrapper
  (`./gradlew` / `./mvnw`) is committed so no machine needs a local install.
- **Virtual threads on**: `spring.threads.virtual.enabled=true` — on Java 21+ this makes
  thread-per-request scale like async without the reactive rewrite (see performance.md).

## Initialize

**Spring Initializr** (start.spring.io or the IDE wizard) with exactly the starters you need —
web, validation, data-jpa/data-mongodb, actuator, testcontainers. Starters are the dependency
management unit; adding raw libraries that a starter exists for forfeits managed versions.

## Configuration (fail fast, typed)

- **`@ConfigurationProperties` records** bound and validated at startup (`@Validated` + Bean
  Validation annotations) — the Spring equivalent of the zod-at-boot rule: a missing/invalid
  property kills the app at start with a clear message. Avoid scattering `@Value` strings.
- **Profiles** (`application.yml` + `application-<profile>.yml`) for environment differences;
  secrets come from env vars / a secret manager import, never committed YAML.
- Enable `spring.config.import` for external config sources deliberately; document the config
  precedence you rely on.

## Local infra

Docker Compose for the dependencies the project actually uses (its database; Kafka/Redis when
present) — Boot's **Docker Compose support**
(`spring-boot-docker-compose`) auto-starts the compose file and wires connection details in dev;
Testcontainers covers tests (testing.md). `./gradlew bootRun` + the compose file is onboarding.

## Checklist

- [ ] Current Java LTS via build toolchain; Boot BOM owns all Spring versions
- [ ] Wrapper committed; starters only, no hand-pinned Spring artifacts
- [ ] All config via validated @ConfigurationProperties; profiles per env; no secrets in YAML
- [ ] Virtual threads enabled; compose file for local dependencies
