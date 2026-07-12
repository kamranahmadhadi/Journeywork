
# Testing

> **Kotlin Multiplatform (Compose) supplement** to `skills/testing/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pyramid

- **Unit**: pure functions/use cases/engine with **kotlin.test** in `commonTest` — run on every target.
- **Integration**: ViewModels/repositories with **kotlinx-coroutines-test** (`runTest`, `TestDispatcher`) + **Turbine** for `Flow`/`StateFlow` assertions. Compose screens with **Compose UI test** (`runComposeUiTest`), asserting on semantics.
- **E2E**: critical user journeys with **Maestro** (`.maestro/*.yaml`) on real Android/iOS builds.

## Standards (why: tests that don't break on refactor)

- Query Compose UI by role/text/content-description, not by tag (use a testTag only as a last resort).
- Test behavior and edge states: loading, error, empty, success.
- Mock the **network boundary** (Ktor **MockEngine**), not your own modules.
- Make tests deterministic: inject `TestDispatcher` and the RNG seam (`DieRoller`); no real time, no real animation timing, no network.

## Running

- **Pure logic / unit tests** (kotlin.test, no Compose): `./gradlew :shared:allTests` — or per target `:shared:testAndroidHostTest` (local JVM) and `:shared:iosSimulatorArm64Test`.
- **Compose UI tests** use `org.jetbrains.compose.ui:ui-test` in `commonTest` with the `runComposeUiTest { setContent { … } }` API (`@OptIn(ExperimentalTestApi::class)` — still experimental). Run on iOS via `:shared:iosSimulatorArm64Test`; on **Android they are instrumented** — `./gradlew :shared:connectedAndroidTest` (the local `android` test config / Android Studio gutter can't run common Compose UI tests).

## Anti-patterns

- Asserting implementation details (private state, call counts of private functions).
- Snapshot-testing everything (brittle, low signal).
- Flaky tests gated on real timers/animations/dispatchers.

## Checklist

- [ ] Behavior + edge states covered in `commonTest`
- [ ] Network boundary mocked (MockEngine); dispatchers + RNG injected
- [ ] Critical paths have Maestro flows
- [ ] Suite is deterministic + green on all targets
