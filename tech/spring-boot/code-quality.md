# Code Quality (Java + Spring Boot)

> **Spring Boot supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first.
> Baseline: current Java LTS, Gradle/Maven, JSpecify nullness (Spring Framework is JSpecify-annotated).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **Formatter: Spotless** (with google-java-format or palantir-java-format) — formatting is a
  build task (`spotlessCheck` in `check`, `spotlessApply` to fix), not an IDE setting.
- **Linter/static analysis: Error Prone** (compile-time bug patterns) + **Checkstyle** where org
  style demands it; **SonarQube/Sonar-lint** if the org runs it. NullAway (with JSpecify
  annotations) turns nullness into build errors — Spring 7's own APIs are JSpecify-annotated, so
  your code can be checked against the framework's actual nullness contracts.
- **One command**: `./gradlew check` runs compile + Spotless + analysis + tests — CI runs exactly
  it (ci-cd-release.md). Document in CLAUDE.md.
- Pre-commit: Spotless on staged files; the heavy checks belong to CI. **Conventional Commits.**

## Modern-Java defaults

- **Records for every DTO/value type**; sealed interfaces + exhaustive `switch` pattern matching
  for closed types (the Java equivalent of the sealed-`when` rule everywhere else in this
  toolkit); `Optional` as a return type only — not fields, not parameters.
- **Lombok: decide once, minimize.** With records and modern Java the remaining value is thin
  (`@Slf4j`, maybe builders). If used: never `@Data` on JPA entities (persistence-storage.md),
  never `@SneakyThrows`. A no-Lombok codebase is a legitimate, simpler choice.
- Immutability by default: `final` fields, `List.copyOf` at boundaries, no setters on domain types.
- **No nulls across boundaries**: JSpecify `@Nullable` where null is real, NullAway enforcing;
  empty collections over null collections, always.

## Spring-specific hygiene

- Constructor injection only (architecture-patterns.md) — this is also what makes classes plain-
  unit-testable, which is what keeps the test pyramid cheap (testing.md).
- **SLF4J with parameterized messages** (`log.info("order {} shipped", id)`) — no string
  concatenation in log calls, no `System.out`, no `printStackTrace()`. MDC carries the correlation
  id (networking-api.md).
- Warnings are errors in CI (`-Werror` with a curated suppression story) — a 4,000-warning build
  hides the one that matters.

## Anti-patterns

- Format debates in review (Spotless decides); IDE-only formatting rules.
- `@SuppressWarnings`/`@SneakyThrows` as reflexes; checked exceptions wrapped into
  `RuntimeException("error")` with the cause dropped.
- Nullable-everything APIs where JSpecify + NullAway would have caught the NPE at compile time.
- Utility-class sprawl (`StringUtils2`) duplicating stdlib/Apache Commons/Guava features.
