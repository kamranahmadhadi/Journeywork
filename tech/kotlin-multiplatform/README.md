# Kotlin Multiplatform (Compose) — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete KMP/Compose-Multiplatform guidance (Android + iOS) supplementing the generic skills in
`skills/`. Each file matches the skill of the same area; read the generic SKILL.md first.

**Baseline: current stable Kotlin, Gradle, AGP, and Compose Multiplatform** — pinned in the
version catalog (`libs.versions.toml`); verify current at setup. *Example, as of July 2026
(illustrative, not a pin): Kotlin 2.4, Gradle 9, AGP 9.*

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | IDE-wizard init, targets, version catalog, expect/actual, BuildKonfig |
| architecture-patterns.md | architecture-patterns | commonMain feature-first layout, source-set boundaries |
| navigation.md | navigation | navigation-compose, @Serializable typed routes, iOS deep-link reality |
| state-management.md | state-management | ViewModel + StateFlow, collectAsStateWithLifecycle, non-JVM viewModel gotcha |
| data-fetching.md | data-fetching | repository over Ktor, Store5, offline patterns |
| networking-api.md | networking-api | Ktor client + plugins, engine per platform, sealed ApiError |
| authentication.md | authentication | Ktor Auth plugin single-flight refresh, Keychain/Keystore, AppAuth |
| persistence-storage.md | persistence-storage | multiplatform-settings/DataStore vs SQLDelight vs secure storage |
| forms-validation.md | forms-validation | UiState-driven forms, kotlinx.serialization DTOs |
| ui-design-system.md | ui-design-system | Material 3 + CompositionLocal tokens, compose-resources |
| accessibility.md | accessibility | Modifier.semantics, 48dp targets, traversal groups |
| animations-gestures.md | animations-gestures | Animatable + deferred reads, graphicsLayer, pointerInput |
| testing.md | testing | kotlin.test/Turbine/MockEngine, runComposeUiTest quirks, Maestro |
| performance.md | performance | recomposition stability, baseline profiles, Instruments |
| security.md | security | R8, BuildKonfig non-secrets, MASVS pass |
| ci-cd-release.md | ci-cd-release | Gradle + Fastlane (supply/match/pilot), version sync |
| internationalization.md | internationalization | compose-resources strings, kotlinx-datetime, RTL |
| push-notifications.md | push-notifications | FCM + APNs behind expect/actual |
| platform-interop.md | platform-interop | interface+Koin over expect/actual classes, cinterop, SKIE, UIKitView gotchas |
| realtime-sockets.md | realtime-sockets | kmp-socketio (Socket.IO ≠ raw WS), server-authoritative protocol |
| code-quality.md | code-quality | detekt 2.0 (dev.detekt) + ktlint-CLI wiring and the gotchas that cost time |
| legacy-onboarding.md | legacy-onboarding | Kotlin ↔ Compose ↔ AGP compatibility matrix, audit points |
| game-engine-ludo.md | domain-core | **Project-specific worked example** — a pure Ludo rules engine (reducer, injected dice, derived geometry) |
