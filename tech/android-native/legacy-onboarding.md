# Legacy Onboarding (audit, interop, migration)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The compatibility chain moves together (why: nothing upgrades in isolation)

**Kotlin ↔ AGP ↔ Compose compiler ↔ Gradle ↔ JDK** are a linked set — bump one and the others must
land in a compatible window. Since Kotlin 2.0 the **Compose compiler is the Kotlin `plugin.compose`**,
so its version tracks Kotlin exactly (the old `kotlinCompilerExtensionVersion` no longer applies). AGP
constrains the Gradle version and the JDK it can run on; Gradle constrains the JDK. Before touching any
one, check the official **AGP/Kotlin/Gradle compatibility matrices** and move the whole chain in one
reviewed step — never nudge Kotlin alone.

## Audit before you change anything

- **Build system**: AGP + Gradle versions; **Groovy (`.gradle`) vs. Kotlin DSL (`.gradle.kts`)**; is
  there a version catalog or hardcoded versions?
- **Reach & UI**: `minSdk`/`targetSdk`; **Compose adoption %** (all Views, all Compose, or a mix — grep
  for `setContent` vs. `setContentView`/XML layouts).
- **DI**: Hilt, Dagger, Koin, or manual? **Legacy async**: `AsyncTask` (removed), Loaders, raw threads,
  **RxJava**, `LiveData` — each is a migration target toward coroutines/`Flow`.
- **`enableJetifier`**: still in `gradle.properties`? It slows every build rewriting old `android.support.*`
  deps — plan to remove it (see below).

## View ↔ Compose interop (the migration seam)

Both directions are first-class; you do **not** rewrite the app in one shot:

- **`ComposeView` inside Views/XML** — drop `<androidx.compose.ui.platform.ComposeView>` into a layout
  and call `.setContent { }`; set `ViewCompositionStrategy.DisposeOnViewTreeLifecycleDestroyed` for
  Fragments. This is how you introduce Compose into a legacy screen.
- **`AndroidView` inside Compose** — host a legacy custom `View`, `MapView`, `AdView`, etc. via
  `AndroidView(factory = { ... }, update = { ... })`.
- **Bridge the theme**: an XML `Theme.AppCompat`/`Material` world and Compose `MaterialTheme` are
  separate. Use **`MdcTheme`/`AppCompatTheme`** (accompanist/`material-components adapter`) to read your
  existing XML theme into Compose so colors/type match during the transition.

## Migrate screen by screen

Convert a **leaf screen** first, keep the rest on Views, ship, repeat. Move `Activity`/`Fragment` logic
into a `ViewModel` + `StateFlow` as you go so the new Compose screen is testable. Retire `AsyncTask`/Rx
in the same pass; wrap `LiveData` with `.asFlow()` (or `collectAsStateWithLifecycle`) rather than a big-bang
rewrite. Land the toolchain upgrade first, then interop, then per-screen conversions — don't interleave.

## Anti-patterns

- Bumping Kotlin (or AGP) alone and hitting Compose-compiler/Gradle/JDK incompatibility.
- Leaving `enableJetifier=true` long after all `android.support.*` deps are gone — pure build tax.
- A big-bang "rewrite everything to Compose" instead of incremental interop, screen by screen.
- Two disconnected themes (XML vs. Compose) so migrated screens look off — bridge via `MdcTheme`.
- Keeping `AsyncTask`/manual threads/`LiveData` chains in code you're already touching for the migration.

## Checklist

- [ ] Compatibility chain (Kotlin/AGP/Compose-compiler/Gradle/JDK) verified against the matrix, moved together
- [ ] Audit captured: AGP/Gradle, KTS vs. Groovy, minSdk, Compose %, DI, legacy async, jetifier
- [ ] Interop in place both ways (`ComposeView` in XML, `AndroidView` in Compose) with a bridged theme
- [ ] Incremental screen-by-screen plan; `enableJetifier` removed once support-lib deps are gone
