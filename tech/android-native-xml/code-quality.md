# Code Quality (detekt, ktlint, Android Lint)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Three tools, three jobs (don't overlap them)

- **ktlint** (or **Spotless** wrapping ktlint) — **formatting only**: import order, indentation,
  trailing commas. Auto-fixable; it should never argue about logic.
- **detekt** — **static analysis / code smells**: complexity, long methods, magic numbers, potential
  bugs. Keep it aimed at Kotlin smells; leave formatting to ktlint and don't duplicate its rules here.
- **Android Lint** — **Android-correctness**: API-level misuse, missing permissions, leaks, and — the big
  win for the View system — **XML layout & resource checks** pure-Kotlin tools can't see: `HardcodedText`
  (strings not in `strings.xml`), `ContentDescription` (missing a11y labels on `ImageView`/icons),
  `UnusedResources`, `RtlHardcoded` (`left`/`right` where `start`/`end` belongs).

Pick ktlint **or** Spotless for formatting, not both, and don't duplicate ktlint rules inside detekt.

## Wire them as Gradle plugins

All three run via `./gradlew` so CI and local behave identically:

```kotlin
plugins {
    alias(libs.plugins.detekt)
    alias(libs.plugins.spotless)   // or the ktlint-gradle plugin
}
detekt { config.setFrom(files("$rootDir/config/detekt/detekt.yml")); buildUponDefaultConfig = true }
```

Generate a starter config with `./gradlew detektGenerateConfig`, commit it, and tune rather than
suppress inline. Run `spotlessApply`/`ktlintFormat` locally; CI runs the `check` variants.

## Android Lint: baseline + fail the build

Configure the `lint { }` DSL in the module and run `./gradlew lint` (or `lintDebug`). Lint scans your
`res/` XML as well as Kotlin, so layout and resource issues gate the build too. On a legacy codebase,
snapshot existing warnings into a checked-in **`lint-baseline.xml`** so only *new* issues fail — then
burn the baseline down over time.

```kotlin
android {
    lint {
        baseline = file("lint-baseline.xml")
        warningsAsErrors = true      // CI: a warning fails the build
        abortOnError = true
        checkDependencies = true     // also lint library modules from :app
        sarifReport = true           // for code-scanning / PR annotations
    }
}
```

Never edit `lint-baseline.xml` by hand; regenerate it by deleting and re-running `lint`.

## Fail the build, not the reviewer

Wire a single aggregate task (`check` depending on `detekt`, `spotlessCheck`, `lint`) so one command
gates a PR. Add a **pre-commit hook** (a Gradle-invoking Git hook, or `pre-commit`) running the fast
formatters locally; keep full `lint`/`detekt` in CI. Violations must **break the build**, not just
print — a warning nobody fails on is noise.

## Anti-patterns

- Running these only in the IDE / by hand — undetected until someone remembers to look.
- ktlint and detekt both enforcing formatting, endlessly fighting each other.
- Blanket `@Suppress` / `tools:ignore` / `//noinspection` or `abortOnError = false` to make CI green.
- Editing `lint-baseline.xml` manually, or letting the baseline grow instead of shrink.
- Muting the XML/resource lint checks, so hardcoded strings and missing `contentDescription` ship.

## Checklist

- [ ] Formatting (ktlint/Spotless), detekt, and Android Lint (incl. layout/resource checks) all run via Gradle
- [ ] Committed configs (`detekt.yml`) and a `lint-baseline.xml` that only shrinks
- [ ] CI sets `warningsAsErrors`/`abortOnError` + `checkDependencies`; violations break the build
- [ ] Pre-commit runs formatters locally; one aggregate `check` task gates every PR
