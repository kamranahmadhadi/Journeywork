# Android Foundations (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts + Fragments).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Initialize

Create the project from **Android Studio → New Project → Empty Views Activity** (or *Basic Views
Activity* for a ready-made single-Activity + Navigation + Fragment skeleton) — **not** the Compose
"Empty Activity". It scaffolds an `Activity`, `res/layout/activity_main.xml`, and `themes.xml`.
Prefer the current Android Studio stable; move the versions it picks into the version catalog.

> Greenfield note: for a brand-new app, Google now recommends Jetpack Compose. Use this stack when
> the project is (or must stay) View-based — an existing codebase, a team standard, or a dependency
> that ships only Views.

## Defaults to confirm on every new project

- **Gradle Kotlin DSL** + a **version catalog** (`gradle/libs.versions.toml`); no hardcoded versions in module scripts.
- **Plugin set** (`plugins { alias(libs.plugins.…) }`): `com.android.application`, `org.jetbrains.kotlin.android`, `com.google.devtools.ksp`, `com.google.dagger.hilt.android`, `androidx.navigation.safeargs.kotlin` (Safe Args), and `kotlin-parcelize` for `@Parcelize` route/DTO args. **No Compose plugin.**
- **ViewBinding on**: `buildFeatures { viewBinding = true }`. Bind views through the generated `…Binding` class — never `findViewById`, and never the removed Kotlin synthetics (`kotlinx.android.synthetic`). Add `dataBinding = true` only if you genuinely need two-way binding / binding adapters.
- **Material Components**: `com.google.android.material` + `androidx.appcompat`; the app theme extends a `Theme.Material3.*` (or `Theme.MaterialComponents.*`) parent.
- **Architecture default**: single `Activity` hosting Fragments via the Navigation Component. Multi-Activity is acceptable for legacy but don't grow it.
- **SDK levels**: `compileSdk`/`targetSdk` at the latest stable; `minSdk` per reach. `targetSdk` bumps are behavior changes — a reviewed task, not a silent edit.
- **Kotlin null-safety**: no `!!`, no unchecked casts. Coroutines/Flow for async; never block the main thread.

## Build & run

- Debug: `./gradlew :app:installDebug` (or Run in Android Studio). Release APK: `assembleRelease`; the **AAB** you ship to Play: `bundleRelease`.
- Keep `org.gradle.configuration-cache=true` + `caching=true` in `gradle.properties`.

## Env & flavors

- Compile-time config via `buildConfigField` + product flavors, read through `BuildConfig` (`buildFeatures { buildConfig = true }`).
- `BuildConfig`/`strings.xml`/the manifest are **not** for secrets — they ship in the APK. Inject build-time values from CI; commit only placeholders.

## Anti-patterns

- `findViewById` scattered through code, or the removed `kotlinx.android.synthetic` imports, instead of ViewBinding.
- Picking the Compose "Empty Activity" wizard by mistake for a Views project.
- Hardcoding versions in module scripts instead of the version catalog.
- Growing a screen-per-Activity structure instead of single-Activity + Fragments + Navigation.
- Bumping `targetSdk` without reviewing that release's behavior changes; secrets in `BuildConfig`/resources.

## Checklist

- [ ] App runs from a clean checkout; single-Activity + Fragments + Navigation scaffolded
- [ ] Version catalog drives versions/plugins; **no** Compose plugin; Safe Args + Hilt + KSP wired
- [ ] ViewBinding enabled; no `findViewById`/synthetics; Material Components theme applied
- [ ] `minSdk`/`targetSdk` set deliberately; no secrets in `BuildConfig`/resources
