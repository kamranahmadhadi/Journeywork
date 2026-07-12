# Android Foundations (Kotlin + Jetpack Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Initialize

Create the project from **Android Studio → New Project → Empty Activity** (the Compose template —
*not* "Empty Views Activity"). It scaffolds a single `app` module with a `MainActivity` calling
`setContent { }`, Compose BOM wired, and a `ui/theme/` package. Prefer the current Android Studio
stable; the wizard picks compatible AGP/Kotlin/Compose versions for you — then move them into the
version catalog.

## Defaults to confirm on every new project

- **Gradle Kotlin DSL** (`build.gradle.kts`) + a **version catalog** (`gradle/libs.versions.toml`) — every version and plugin lives there, referenced as `libs.…`. No hardcoded versions in module scripts.
- **Plugin set** (via `plugins { alias(libs.plugins.…) }`): `com.android.application`, `org.jetbrains.kotlin.android`, `org.jetbrains.kotlin.plugin.compose` (the Compose compiler is a Kotlin plugin from Kotlin 2.0 — *not* `composeOptions`/`kotlinCompilerExtensionVersion` anymore), `com.google.devtools.ksp`, and `com.google.dagger.hilt.android`.
- **Compose via BOM**: `implementation(platform(libs.androidx.compose.bom))`, then unversioned `androidx.compose.*` artifacts. `buildFeatures { compose = true }`.
- **SDK levels**: `compileSdk`/`targetSdk` at the latest stable API; `minSdk` per product reach (21–26 typical). `targetSdk` bumps are behavior changes — treat as a reviewed task, not a silent edit.
- **Kotlin null-safety**: no `!!`, no unchecked casts. Coroutines/Flow for async; never block the main thread.
- **Java/JVM target** aligned across AGP and Kotlin (`compileOptions` + `kotlin { jvmToolchain(…) }`).

## Build & run

- Debug build/install: `./gradlew :app:installDebug` (or Run in Android Studio on an emulator/device).
- `./gradlew :app:assembleRelease` builds APKs; `:app:bundleRelease` builds the **AAB** you ship to Play.
- Keep `org.gradle.configuration-cache=true` and `caching=true` in `gradle.properties` for fast builds.

## Env & flavors

- Compile-time config via **`buildConfigField`** and **product flavors** (`flavorDimensions`), read through `BuildConfig`. Enable `buildFeatures { buildConfig = true }`.
- `BuildConfig` is **not** for secrets — it ships in the APK and is trivially extracted. Keep real secrets server-side; inject build-time values from CI, not from committed files.
- Commit a placeholder `local.properties`/`secrets.defaults.properties`; never the real one.

## Anti-patterns

- Hardcoding versions in module `build.gradle.kts` instead of the version catalog.
- Leaving the legacy `composeOptions { kotlinCompilerExtensionVersion }` block after moving to Kotlin 2.0's Compose plugin (ignored/among build breakage).
- Bumping `targetSdk` blindly without reviewing that release's behavior changes.
- Putting secrets in `BuildConfig`, `strings.xml`, or the manifest.

## Checklist

- [ ] App runs on an emulator/device from a clean checkout
- [ ] Version catalog drives all versions/plugins; Compose via BOM
- [ ] Compose compiler is the Kotlin `plugin.compose`; Hilt + KSP wired
- [ ] `minSdk`/`targetSdk` set deliberately; no secrets in `BuildConfig`/resources
