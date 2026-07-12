
# KMP Foundations (Compose Multiplatform)

> **Kotlin Multiplatform (Compose) supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Initialize

Per the official quickstart, create the project from the **IDE wizard** — IntelliJ IDEA or Android
Studio → *New Project* → **Kotlin Multiplatform** — with the **Kotlin Multiplatform IDE plugin**
installed (needs recent IDE versions; the plugin pulls required dependencies). Leave the **"Share UI"**
options selected to use **Compose Multiplatform** for shared UI. The web wizard at kmp.jetbrains.com is
an alternative. This produces `shared/`, `androidApp`, and `iosApp` — real modules you own and edit
directly; `shared` exposes an iOS framework (`baseName = "Shared"`, `isStatic`).

## Defaults to confirm on every new project

- **Targets**: `androidLibrary` + `iosArm64()` + `iosSimulatorArm64()` (add `iosX64` only for Intel sims).
- **Compose Multiplatform**: shared UI in `commonMain`; Material 3. `composeMultiplatform` + `composeCompiler` plugins applied.
- **Version catalog**: all versions in `gradle/libs.versions.toml`. Respect the **Kotlin ↔ Compose-Multiplatform ↔ compose-compiler** compatibility matrix — they move together.
- **Kotlin null-safety**: no `!!`, no unchecked casts. Consider `explicitApi()` for shared library surface.

## Source sets & `expect`/`actual`

- `commonMain` is the default home — write here unless you truly need a platform API.
- Platform code goes in `androidMain`/`iosMain` as **`actual`** implementations of a `commonMain` **`expect`** declaration (see `Platform.kt`/`Platform.android.kt`/`Platform.ios.kt` already in this repo).
- `commonMain` must not depend on Android-only libraries (most AndroidX). Verify a dependency's KMP + iOS target support before adding it — search **klibs.io** (JetBrains' KMP library index).

## Native build basics

- Android: `./gradlew :androidApp:assembleDebug`. SDK/AGP versions live in `libs.versions.toml` + the `shared` `androidLibrary {}` block.
- iOS: open `iosApp/` in Xcode and run. Gradle builds the `Shared` framework (the Xcode build phase invokes `embedAndSignAppleFrameworkForXcode`); `iosApp` is a thin SwiftUI shell over `MainViewControllerKt.MainViewController()`.
- Keep `org.gradle.configuration-cache` + `caching` on (already set in `gradle.properties`).

## Env & flavors

- Use **BuildKonfig** (or Android product flavors + iOS `Config.xcconfig`) for compile-time config; never bake real secrets into the binary.
- iOS: xcconfig per configuration. Android: product flavors in the app module.
- Never commit real secrets; commit an example/placeholder instead.

## Anti-patterns

- Putting platform code (or an Android-only dependency) in `commonMain`.
- Calling `Dispatchers.Main`/`Default` directly in logic instead of injecting a dispatcher.
- Bumping Kotlin without bumping Compose/compiler to a compatible version (build breakage).
- Hand-editing generated framework/build output.

## Checklist

- [ ] App boots on Android emulator + iOS simulator
- [ ] Targets + Compose plugins configured; version catalog drives versions
- [ ] `commonMain` free of platform-only deps; platform code behind `expect`/`actual`
- [ ] ktlint + detekt configured; secrets kept out of the binary
