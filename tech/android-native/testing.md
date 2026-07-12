# Testing (JVM unit, Compose UI, Hilt, E2E)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/testing/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The two source sets (why: speed vs. fidelity)

`src/test/` runs on the **JVM** (fast, no device) — ViewModels, use cases, repositories, mappers.
`src/androidTest/` runs **instrumented** on an emulator/device — Compose UI, DAO, anything touching
real framework. Keep the pyramid heavy at the JVM base. **JUnit4** is still the Android default runner
(`@RunWith(AndroidJUnit4::class)` for instrumented; JUnit5 needs an extra plugin and doesn't run
instrumented tests).

## JVM unit: coroutines, Flow, fakes

- **`runTest { }`** (`kotlinx-coroutines-test`) for suspend code; it skips virtual delays. Inject a
  `TestDispatcher` (`StandardTestDispatcher`/`UnconfinedTestDispatcher`) into the class under test —
  never let it reach for `Dispatchers.IO`. Swap `Dispatchers.Main` with a `MainDispatcherRule`
  (`Dispatchers.setMain`) so `viewModelScope` works in tests.
- **Turbine** for asserting `Flow`/`StateFlow` emissions: `flow.test { assertEquals(x, awaitItem()) }`.
- **Prefer fakes over mocks for repositories** — a hand-written `FakeNewsRepository` backed by a
  `MutableStateFlow` is more robust than `MockK` stubbing a chain of `every { }`. Reserve **MockK**
  (`mockk`, `coEvery`, `coVerify`) for narrow collaborators and interaction checks.

## Compose UI tests

`createComposeRule()` for pure composables; `createAndroidComposeRule<Activity>()` when you need a real
Activity/Hilt. Find nodes by semantics — `onNodeWithText`, `onNodeWithContentDescription`, or
`onNodeWithTag` against a `Modifier.testTag("...")`. Assert/act with `assertIsDisplayed()`,
`performClick()`, `performTextInput()`.

```kotlin
@get:Rule val rule = createComposeRule()
@Test fun showsError() {
    rule.setContent { HomeScreen(HomeUiState(error = "Offline")) }
    rule.onNodeWithText("Offline").assertIsDisplayed()
}
```

Disable animations and use `rule.mainClock`/`waitUntil { }` instead of `Thread.sleep` for async UI.

## Robolectric, Hilt & instrumented/E2E

- **Robolectric** runs Android framework classes on the JVM (SQLite, `Context`, resources) — good for
  DAO/parsing tests without a device, at some fidelity cost. Keep genuinely device-dependent tests instrumented.
- **Hilt tests**: `@HiltAndroidTest` + `@get:Rule HiltAndroidRule(this)`, launched via a
  `HiltTestApplication` (custom `AndroidJUnitRunner`). Swap production modules with test doubles using
  **`@TestInstallIn`** (replaces a module app-wide) or `@UninstallIn` + `@BindValue` for one test.
- Run instrumented suites on **Gradle Managed Devices** (`./gradlew pixel6api34DebugAndroidTest`) for
  reproducible CI, or a local emulator. **Maestro** (flow YAML) or **UI Automator** for cross-app E2E.

## Anti-patterns

- Hardcoded `Dispatchers.IO`/`Dispatchers.Main` in production code, leaving tests flaky or hung.
- `Thread.sleep` / real delays instead of `runTest` virtual time or `waitUntil { }`.
- Deep MockK stub chains to fake a repository where a small fake `Flow` would be clearer and stabler.
- Finding Compose nodes by tree position instead of semantics/`testTag`; asserting on pixels.
- Putting fast ViewModel/logic tests in `androidTest/`, paying emulator cost for no framework need.

## Checklist

- [ ] Logic tested on JVM with `runTest` + injected `TestDispatcher`; `Dispatchers.Main` swapped via a rule
- [ ] Flows asserted with Turbine; repositories faked, MockK reserved for interaction checks
- [ ] Compose tests query by semantics/`testTag`; no `Thread.sleep`
- [ ] Hilt doubles via `@TestInstallIn`/`@BindValue`; instrumented suite runs on a Managed Device in CI
