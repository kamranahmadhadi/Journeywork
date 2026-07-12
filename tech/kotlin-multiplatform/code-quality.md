
# Code Quality

> **Kotlin Multiplatform (Compose) supplement** to `skills/code-quality/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **Kotlin** with strict null-safety — no `!!`, no unchecked casts, no platform-type leaks. Consider `explicitApi()` for the shared surface.
- **detekt** (static analysis, complexity, smells) is configured and wired into `check` — run `./gradlew detekt`. See "detekt setup" below.
- **ktlint** (formatting) runs as the official CLI via root `ktlintCheck` / `ktlintFormat` JavaExec tasks — run `./gradlew ktlintCheck`. See "ktlint setup" below. detekt intentionally does *not* do formatting (that's ktlint's job — keep them separate).
- **Git pre-commit hook** lives at `.githooks/pre-commit` (committed) and runs `ktlintCheck` then `detekt` when Kotlin is staged. Activate per clone with `git config core.hooksPath .githooks`. Bypass one commit with `git commit --no-verify`.
- **Conventional Commits** for messages.

## detekt setup (this repo)

<!-- keep-in-sync: detekt-2.0 facts mirrored in tech/android-native/code-quality.md and tech/android-native-xml/code-quality.md — update all copies together -->

Configured once for all modules in the root `build.gradle.kts` `subprojects {}` block; config + baselines live in `config/detekt/`.

- **Version line matters: use detekt 2.0.x (`dev.detekt`), never the 1.23.x "stable" line.** 1.23.x fails to load under AGP 9 (can't resolve `BaseExtension`) and mis-parses Kotlin 2.4 metadata (floods false positives). Only the 2.0 line supports Kotlin 2.4 / Gradle 9 / AGP 9. As of 2026-07 that line is still **alpha** — pin the exact version (its DSL can shift between alphas).
- **Most detekt docs/StackOverflow answers are 1.x and are wrong for 2.0.** The renames: plugin id `io.gitlab.arturbosch.detekt` → **`dev.detekt`**; Maven group → **`dev.detekt`**; the ktlint rules artifact `detekt-formatting` → **`detekt-rules-ktlint-wrapper`**; the yml ruleset key `formatting` → **`ktlint`**; `DetektExtension` is now fully lazy (`Property`/`ConfigurableFileCollection`) so use `.set(...)` / `.setFrom(...)`, **not** `baseline = file(...)`. Classes are under `dev.detekt.gradle.*`.
- **Third-party rule sets must be built for the 2.0 API** — the rule API moved to `dev.detekt.api`, so 1.x artifacts fail to load. For Compose-specific smells use the maintained **io.nlopez `compose-rules`** (detekt-2.0 support from 0.5.x); the older Twitter/appKode artifacts are 1.x-only and unmaintained.
- **Wiring gotchas that cost time:**
  - The `libs` version-catalog accessor does **not** resolve inside a root `subprojects {}` closure — capture any `libs.*` provider in a root-scope `val` first, then reference that val inside the closure.
  - KMP source sets don't match detekt's default `src/main/kotlin` layout, so the top-level `detekt` task scans nothing unless you set `source.setFrom(...)` with every source set (`commonMain`, `androidMain`, `iosMain`, tests, plus `src/main/kotlin` for the Android app). Missing dirs are ignored, so one uniform list works for every module.
  - detekt 2.0 auto-registers a per-source-set task (`detekt<SourceSet>SourceSet`) and a per-compilation type-resolution task (`detekt<Compilation><Target>`) for each module, **but only the aggregate `detekt` task is wired into `check`** — so only the aggregate needs a baseline. The aggregate runs *without* type resolution (fast, covers all platforms incl. iOS uniformly); type-resolution-only rules don't run, which is an accepted trade-off.
- **Config:** `config/detekt/detekt.yml` with `buildUponDefaultConfig = true`, so keep it to intentional deviations only (dump defaults for reference with `./gradlew detektGenerateConfig`). Compose composables are PascalCase, so `FunctionNaming: ignoreAnnotated: ['Composable']` (nested under the `naming:` ruleset — it is not a top-level key) is required or every composable is flagged.
- **Baselines:** one per module at `config/detekt/baseline-<module>.xml`, absorbing today's findings so the gate only fails on *new* issues. Regenerate after intentional pre-existing findings with `./gradlew detektBaseline`.

## ktlint setup (this repo)

- **Single source of truth for formatting is `.editorconfig`** (repo root) — both ktlint and the
  IDE read it. Never encode formatting rules anywhere else (no detekt ktlint-wrapper ruleset, no
  IDE-only settings). Style is `intellij_idea` (not `ktlint_official`) so Android-Studio-formatted
  code passes without fighting the formatter; composables are exempt from function-naming via
  `ktlint_function_naming_ignore_when_annotated_with = Composable`.
- **Deliberately NOT a Gradle plugin.** ktlint is wired as the official CLI
  (`com.pinterest.ktlint:ktlint-cli`, pinned in the catalog) run by two root-level `JavaExec`
  tasks in `build.gradle.kts` — this stack (Gradle 9 / AGP 9 / Kotlin 2.4) already broke
  detekt 1.x, and the CLI has no plugin-compatibility surface. The dependency needs the
  `Bundling.EXTERNAL` attribute (ktlint-cli's default variant is a shadowed fat jar).
  - `ktlintCheck` — verification, runs with `--baseline=config/ktlint/baseline.xml`.
  - `ktlintFormat` — auto-fix (`--format`), runs **without** the baseline on purpose: fixing a
    baselined finding is always welcome.
- **Baseline gotcha:** if the baseline file is missing, ktlint *generates it from current
  violations and still exits non-zero on that same run* — the very next run is green. A first-run
  failure right after deleting/regenerating the baseline is expected, not a regression.
- With the Gradle configuration cache warm, `ktlintCheck` completes in ~1s — cheap enough for
  hooks.

## Standards (why: consistency + reviewable diffs)

- Name things by intent; small, single-purpose functions and composables.
- Prefer immutability: `val`, `data class` + `copy()`, immutable collections. Model alternatives as `sealed` types and handle them with exhaustive `when`.
- No dead code, commented-out blocks, or stray `println`/debug logging in committed code.
- Imports ordered/auto-fixed by ktlint; no wildcard imports unless the style allows it.

## Definition of "passing"

`./gradlew build detekt ktlintCheck :shared:allTests` clean across targets (`build`/`check` already pulls in the aggregate `detekt` task; `ktlintCheck` is a root task and must be listed explicitly). CI runs the same.

## Anti-patterns

- Suppressing a lint/detekt rule inline to "make it pass" without justification.
- `!!`, unchecked casts, or `@Suppress("UNCHECKED_CAST")` to silence the compiler.
- Formatting debates in review (ktlint decides).

## Checklist

- [ ] detekt + ktlint clean (`./gradlew detekt ktlintCheck`); build green on all targets
- [ ] Committed configs (`detekt.yml`, `.editorconfig`) and baselines (detekt/ktlint) that only shrink
- [ ] Pre-commit hook active (`git config core.hooksPath .githooks`)
- [ ] Conventional commits
- [ ] No `!!` / dead code / debug logging
