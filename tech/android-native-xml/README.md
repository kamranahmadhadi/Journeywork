# Android-native XML/Views (Kotlin + View system) — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete guidance for **Android-only** apps written in **Kotlin with the XML/View system** —
layouts in `res/layout/`, Fragments, the Navigation Component, Material Components, ViewBinding.
Supplements the generic skills in `skills/`. Each file matches the skill of the same area; read the
generic SKILL.md first.

This folder is **self-contained** — every area file holds its full guidance, so the stack works when
installed on its own. Below-the-UI concerns (networking, persistence, auth, security, CI/CD, push,
realtime, code quality) happen to be nearly identical to the Jetpack Compose Android stack, but the
content lives here directly rather than pointing elsewhere.

> **Not this stack?** If the UI is **Jetpack Compose**, use the `android-native` stack. iOS +
> Android from shared Kotlin → `kotlin-multiplatform`. React/JS UI over a native shell →
> `react-native`.

**Baseline: current stable Kotlin, Gradle, AGP, AndroidX (AppCompat, Fragment, Navigation,
Material Components).** All pinned in the version catalog (`gradle/libs.versions.toml`); verify
current at setup. *Example, as of July 2026 (illustrative, not a pin): Kotlin 2.x, Gradle 9, AGP 9,
`compileSdk`/`targetSdk` at the latest API level.*

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | Android Studio "Empty Views Activity", ViewBinding, Material Components, Safe Args plugin, single-Activity + Fragments |
| architecture-patterns.md | architecture-patterns | single-Activity + Fragments, MVVM (ViewModel + StateFlow/LiveData + ViewBinding), Hilt, layering |
| navigation.md | navigation | Navigation Component, XML nav graph, `NavHostFragment`, Safe Args, deep links via `<deepLink>` + manifest |
| state-management.md | state-management | ViewModel + StateFlow (`repeatOnLifecycle`) or LiveData, ViewBinding observation, `SavedStateHandle` |
| ui-design-system.md | ui-design-system | `themes.xml`/`styles.xml`, Material Components, theme attributes (`?attr/…`), `values-night`, custom Views |
| forms-validation.md | forms-validation | `TextInputLayout` error + `doAfterTextChanged`, validation in the ViewModel, submit gating |
| accessibility.md | accessibility | `contentDescription`, `labelFor`, `importantForAccessibility`, 48dp targets, focus order, TalkBack |
| animations-gestures.md | animations-gestures | `ViewPropertyAnimator`/`ObjectAnimator`, MotionLayout, Transitions API, `GestureDetector`, RecyclerView animators |
| performance.md | performance | flat `ConstraintLayout`, overdraw, RecyclerView (`DiffUtil`/ViewHolder), `ViewStub`, Layout Inspector, Baseline Profiles |
| testing.md | testing | Espresso, `FragmentScenario`, Robolectric, JUnit/MockK/Turbine, Hilt test |
| legacy-onboarding.md | legacy-onboarding | auditing View codebases, synthetics/`findViewById` → ViewBinding, optional incremental View → Compose |
| data-fetching.md | data-fetching | repository/Room/Retrofit, offline-first, `RemoteMediator`; Paging 3 via `PagingDataAdapter`/RecyclerView + `LoadStateAdapter` |
| platform-interop.md | platform-interop | Activity Result via `registerForActivityResult`, permissions, foreground-service types, WorkManager; `ComposeView` to adopt Compose incrementally |
| internationalization.md | internationalization | `strings.xml` + plurals via `getQuantityString`, per-app language, RTL `start`/`end` + `autoMirrored` |
| networking-api.md | networking-api | Retrofit + OkHttp + kotlinx.serialization, interceptors, sealed error model, timeouts |
| authentication.md | authentication | AppAuth (PKCE), Keystore-backed token storage, OkHttp `Authenticator` single-flight refresh, BiometricPrompt |
| persistence-storage.md | persistence-storage | Room vs DataStore vs EncryptedSharedPreferences; migrations; off-main-thread I/O |
| security.md | security | R8 shrink/obfuscate, Network Security Config, EncryptedSharedPreferences, no secrets in code, MASVS |
| ci-cd-release.md | ci-cd-release | Gradle + signing config, AAB via bundle, Fastlane `supply` / Play Publisher, Gradle Managed Devices |
| push-notifications.md | push-notifications | FCM, notification channels (O+), `POST_NOTIFICATIONS` runtime permission (13+), data vs notification |
| code-quality.md | code-quality | detekt 2.0 (`dev.detekt`) migration + gotchas, ktlint via `.editorconfig`/Spotless, Android Lint for layouts/resources (`HardcodedText`, `RtlHardcoded`), lint baseline, CI wiring |
| realtime-sockets.md | realtime-sockets | OkHttp WebSocket / Ktor / Socket.IO, connection owned by a repository/ViewModel, reconnect/backoff |
