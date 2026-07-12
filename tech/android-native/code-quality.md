# Code Quality (detekt, ktlint, Android Lint)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Three tools, three jobs (don't overlap them)

- **ktlint** (or **Spotless** wrapping ktlint) — **formatting only**: import order, indentation,
  trailing commas. Auto-fixable; it should never argue about logic.
- **detekt** — **static analysis / code smells**: complexity, long methods, magic numbers, potential
  bugs. Add the **`compose-rules`** rule set (the maintained io.nlopez artifact — the original
  Twitter/appKode rules are unmaintained and detekt-1.x-only) for Compose-specific smells
  (composable naming, `Modifier` param order/default, remembering unstable state).
- **Android Lint** — **Android-correctness**: API-level misuse, missing permissions, resource/manifest
  issues, leaks, and Compose lint rules shipped by AndroidX. This one catches what pure-Kotlin tools can't.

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

## detekt on a modern toolchain: 2.0 (`dev.detekt`), not the 1.x line

<!-- keep-in-sync: detekt-2.0 facts mirrored in tech/kotlin-multiplatform/code-quality.md and tech/android-native-xml/code-quality.md — update all copies together -->

On **AGP 9 / Kotlin 2.4 / Gradle 9**, use **detekt 2.0.x, published under the `dev.detekt`
coordinates** — the older 1.23.x "stable" line fails to load under AGP 9 (can't resolve
`BaseExtension`) and mis-parses Kotlin 2.4 metadata into a flood of false positives. As of
2026-07 the 2.0 line is still **alpha**, so pin the exact version — its DSL shifts between alphas.

Most detekt docs and StackOverflow answers predate 2.0 and are **wrong** for it. The renames that
cost time:

| 1.x | 2.0 |
|---|---|
| plugin id `io.gitlab.arturbosch.detekt` | **`dev.detekt`** |
| Maven group `io.gitlab.arturbosch.detekt` | **`dev.detekt`** |
| ktlint-wrapper artifact `detekt-formatting` | **`detekt-rules-ktlint-wrapper`** |
| yml ruleset key `formatting` | **`ktlint`** |
| `baseline = file(...)` (eager) | lazy — `.set(...)` / `.setFrom(...)` (`DetektExtension` is `Property`/`ConfigurableFileCollection`; classes under `dev.detekt.gradle.*`) |

Point the `libs.plugins.detekt` alias at `dev.detekt`. In a **multi-module** build configured from a
root `subprojects {}` block, the `libs` version-catalog accessor does **not** resolve inside that
closure — capture the `libs.*` provider in a root-scope `val` first, then use it inside.

What 2.0 means for the rest of this file's advice:

- **Third-party rule sets must be built for the 2.0 API** — the rule API moved to `dev.detekt.api`,
  so 1.x-built artifacts fail to load. For the Compose rules recommended above, that means the
  maintained **io.nlopez `compose-rules`** artifact (detekt-2.0 support from 0.5.x); the original
  Twitter and appKode artifacts are 1.x-only and unmaintained.
- Compose composables are PascalCase, so exempt them in `detekt.yml` — the option nests under the
  `naming:` ruleset:

  ```yaml
  naming:
    FunctionNaming:
      ignoreAnnotated: ['Composable']
  ```

- **A baseline only works if you wire it** — detekt has no path convention of its own; set it in the
  `detekt {}` block, e.g. `baseline.set(file("$rootDir/config/detekt/baseline-${project.name}.xml"))`
  per module. `./gradlew detektBaseline` (re)generates at whatever path you wired, absorbing today's
  findings so the gate fails only on *new* issues.
- The plain `detekt` task runs **without type resolution**, so type-resolution-only rules never fire
  in the default `check` gate — they only run via the per-variant `detekt<Variant>` tasks.

## ktlint: rules live in `.editorconfig`

Keep every ktlint rule in the repo-root **`.editorconfig`** (ktlint and Android Studio both read it) —
don't split style between plugin config and IDE settings. Set **`ktlint_code_style = intellij_idea`**:
ktlint's default since 1.0 is `ktlint_official`, which deliberately diverges from Android Studio's
formatter and turns every IDE reformat into whole-file churn. Exempt composables with
`ktlint_function_naming_ignore_when_annotated_with = Composable`.

For legacy code, know which baseline mechanism your wiring actually has: **Spotless has no ktlint
baseline** (its legacy-code tool is `ratchetFrom`, which limits formatting to files changed since a
given ref); the **ktlint-gradle plugin** supports one but only creates it via the explicit
`ktlintGenerateBaseline` task; only the raw **`ktlint-cli`** `--baseline=` flag auto-generates a
missing baseline — and that generating run still exits non-zero (the next run is green), so a red
run right after deleting the baseline is expected there, not a regression. If the Gradle
integrations lag your toolchain, run `ktlint-cli` from a root `JavaExec` task — the dependency needs
the `Bundling.EXTERNAL` attribute (its default variant is a shadowed fat jar).

## Android Lint: baseline + fail the build

Configure the `lint { }` DSL in the module and run `./gradlew lint` (or `lintDebug`). On a legacy
codebase, snapshot existing warnings into a checked-in **`lint-baseline.xml`** so only *new* issues fail
— then burn the baseline down over time.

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
- Blanket `@Suppress` / `//noinspection` or `abortOnError = false` to make CI green.
- Editing baseline files (`lint-baseline.xml`, detekt/ktlint baselines) by hand, or letting any baseline grow instead of shrink.
- Skipping the Compose lint/detekt rule set, so `Modifier` and remember smells slip through.

## Checklist

- [ ] Formatting (ktlint/Spotless), detekt (+ Compose rules), and Android Lint all run via Gradle
- [ ] Committed configs (`detekt.yml`, `.editorconfig`) and baselines (`lint-baseline.xml`, detekt/ktlint) that only shrink
- [ ] CI sets `warningsAsErrors`/`abortOnError` + `checkDependencies`; violations break the build
- [ ] Pre-commit runs formatters locally; one aggregate `check` task gates every PR
