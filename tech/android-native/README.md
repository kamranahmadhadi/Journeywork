# Android-native (Kotlin + Jetpack Compose) — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete guidance for **Android-only** apps written in **Kotlin with Jetpack Compose** on the
standard AndroidX/Jetpack libraries. Supplements the generic skills in `skills/`. Each file matches the skill of the same area; read the generic
SKILL.md first.

> **Not this stack?** If the project targets iOS *and* Android from shared Kotlin, use
> `tech/kotlin-multiplatform/` instead. If the UI is React/JS over a native shell, use
> `tech/react-native/`. If it's a native Android app whose UI is the **XML/View system**
> (layouts + Fragments, not Compose), use `tech/android-native-xml/`. This folder is for a
> single-platform Android app whose UI is **Jetpack Compose**.

**Baseline: current stable Kotlin, Gradle, AGP, Compose (BOM), and the AndroidX Jetpack
libraries** — all pinned in the version catalog (`gradle/libs.versions.toml`); verify current at
setup. *Example, as of July 2026 (illustrative, not a pin): Kotlin 2.x, Gradle 9, AGP 9, Compose
compiler via the Kotlin Compose plugin, `compileSdk`/`targetSdk` at the latest API level.*

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | Android Studio "Empty Activity", Gradle KTS + version catalog, Compose BOM, plugin set (AGP, kotlin.android, compose, ksp, hilt), sdk levels |
| architecture-patterns.md | architecture-patterns | official UI/domain/data layering, module-per-feature, Hilt DI, unidirectional flow |
| navigation.md | navigation | navigation-compose, `@Serializable` type-safe routes, Nav3 alpha note, deep links via intent filters |
| state-management.md | state-management | ViewModel + StateFlow, collectAsStateWithLifecycle, SavedStateHandle for process death |
| data-fetching.md | data-fetching | repository over Retrofit + Room, single source of truth, Paging 3, WorkManager sync |
| networking-api.md | networking-api | Retrofit + OkHttp + kotlinx.serialization, interceptors, sealed error model, timeouts |
| authentication.md | authentication | AppAuth-Android (PKCE), Keystore-backed token storage, OkHttp Authenticator single-flight refresh, BiometricPrompt |
| persistence-storage.md | persistence-storage | Room vs DataStore (Preferences/Proto) vs EncryptedSharedPreferences; SharedPreferences is legacy |
| forms-validation.md | forms-validation | UiState-driven forms, validation in ViewModel/use case, TextField error/supportingText |
| ui-design-system.md | ui-design-system | Material 3 + dynamic color, tokens via CompositionLocal, stateless primitives, `@Preview` |
| accessibility.md | accessibility | `Modifier.semantics`, 48dp targets, TalkBack, merge/clearAndSet, Accessibility Scanner |
| animations-gestures.md | animations-gestures | animate*AsState/Animatable/updateTransition, pointerInput, graphicsLayer, deferred reads |
| testing.md | testing | JUnit4/Turbine/MockK, Compose UI test rules, Robolectric, Hilt test, Macrobenchmark, Maestro |
| performance.md | performance | recomposition stability (`@Immutable`/`@Stable`), strong skipping, compiler metrics, Baseline Profiles |
| security.md | security | R8 shrink/obfuscate, Network Security Config, EncryptedSharedPreferences, no secrets in code, MASVS |
| ci-cd-release.md | ci-cd-release | Gradle + signing config, AAB via bundle, Fastlane `supply` / Play Publisher, Gradle Managed Devices |
| internationalization.md | internationalization | `strings.xml` + plurals, per-app language (Android 13+), RTL start/end, ICU formatting |
| push-notifications.md | push-notifications | FCM, notification channels (O+), `POST_NOTIFICATIONS` runtime permission (13+), data vs notification |
| platform-interop.md | platform-interop | Activity Result APIs, runtime permissions, foreground service types (14), WorkManager, AndroidView/ComposeView |
| realtime-sockets.md | realtime-sockets | OkHttp WebSocket / Ktor client / Socket.IO, lifecycle-aware connection, reconnect/backoff |
| code-quality.md | code-quality | detekt 2.0 (`dev.detekt`) migration + gotchas, ktlint via `.editorconfig` (or Spotless), Android Lint baseline, CI wiring |
| legacy-onboarding.md | legacy-onboarding | Kotlin ↔ AGP ↔ Compose-compiler matrix, View → Compose interop migration, audit points |
