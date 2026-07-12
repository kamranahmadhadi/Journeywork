# CI/CD & Release (Java + Spring Boot)

> **Spring Boot supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first —
> and the tech/docker + tech/kubernetes files if you ship containers (the usual case).
> Baseline: current stable Spring Boot, Gradle/Maven, Actuator.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pipeline shape

- **On PR**: `./gradlew check` (compile + tests + static analysis — one command, same as local),
  then build the image. JVM CI wants **dependency caching** (Gradle/Maven caches) and the Gradle
  build cache — cold JVM builds are minutes; warm ones seconds.
- **On main/tag**: build the image once, tag with the git SHA, promote by digest (the docker file
  owns the mechanics).

## Building the image (two good paths)

- **Buildpacks built in**: `./gradlew bootBuildImage` / `mvn spring-boot:build-image` — produces a
  layered, non-root, sensible-JVM image with zero Dockerfile to maintain. Default choice.
- **Dockerfile with layered jars**: Boot's layertools split the fat jar into
  dependencies/spring-boot-loader/snapshot-deps/application layers so the fat jar doesn't
  invalidate the whole cache on every commit — use this when you need Dockerfile control
  (distroless bases, corporate scanners).
- Either way: JRE-only runtime (jlink'd or temurin-jre), `MaxRAMPercentage` set, non-root
  (tech/docker/security.md).

## The three production behaviors (Boot gives them to you — wire them, don't rebuild them)

1. **Health split is built in**: Actuator liveness (`/actuator/health/liveness`) and readiness
   (`/actuator/health/readiness`) groups — enabled by default on Kubernetes. Put your dependency
   checks (DB ping, Kafka) in the **readiness** group only; liveness stays dependency-free (the
   restart-storm rule in tech/kubernetes).
2. **Graceful shutdown is default** (`server.shutdown: graceful` since Boot 3.4): on SIGTERM the
   server stops accepting, in-flight requests drain within `spring.lifecycle.timeout-per-shutdown-phase`,
   Kafka containers and pools close in order. Verify it in the image smoke test; don't disable it.
3. **Migrations as a deploy step**: Flyway runs before the new version takes traffic (K8s Job or
   a bounded startup policy), backward-compatible per the expand/contract rule
   (persistence-storage.md).

## Versioning & observability

Semver + git tag; build info baked in via the Boot plugin (`bootBuildInfo` → `/actuator/info`) so
"which build is this pod" is an endpoint, not archaeology. Micrometer + tracing (OTLP) configured
from day one; alert on error rate, p95, Hikari saturation, consumer lag.

## Anti-patterns

- CI running a different command than local `check`; skipping the image-boot smoke test.
- Dependency checks in the liveness probe (cluster-wide restart storm on a Redis blip).
- `ddl-auto: update` as the "migration strategy" (see persistence-storage.md).
- Uncached Gradle/Maven in CI (10-minute builds nobody investigates).
