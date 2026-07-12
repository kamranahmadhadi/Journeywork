# Testing (JVM unit, Espresso, Hilt, E2E)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/testing/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The two source sets (why: speed vs. fidelity)

`src/test/` runs on the **JVM** (fast, no device) — ViewModels, use cases, repositories, mappers.
`src/androidTest/` runs **instrumented** on an emulator/device — Espresso UI, DAO, anything touching
the real framework. Keep the pyramid heavy at the JVM base. **JUnit4** is still the Android default
runner (`@RunWith(AndroidJUnit4::class)` for instrumented; JUnit5 needs an extra plugin and doesn't
run instrumented tests).

## JVM unit: coroutines, Flow, fakes

- **`runTest { }`** (`kotlinx-coroutines-test`) for suspend code; it skips virtual delays. Inject a
  `TestDispatcher` (`StandardTestDispatcher`/`UnconfinedTestDispatcher`) into the class under test —
  never let it reach for `Dispatchers.IO`. Swap `Dispatchers.Main` with a `MainDispatcherRule`
  (`Dispatchers.setMain`) so `viewModelScope` works in tests.
- **Turbine** for asserting `Flow`/`StateFlow` emissions: `flow.test { assertEquals(x, awaitItem()) }`.
- **Prefer fakes over mocks for repositories** — a hand-written `FakeNewsRepository` backed by a
  `MutableStateFlow` is more robust than `MockK` stubbing a chain of `every { }`. Reserve **MockK**
  (`mockk`, `coEvery`, `coVerify`) for narrow collaborators and interaction checks.

## Espresso — instrumented View-system UI tests

- Find and assert: `onView(withId(R.id.…))` / `withText(…)` from **`ViewMatchers`**, then
  `.check(matches(isDisplayed()))`.
- Act: **`ViewActions`** — `perform(click())`, `typeText()`, `scrollTo()`, `closeSoftKeyboard()`.
- RecyclerView: `RecyclerViewActions.actionOnItemAtPosition<VH>(pos, click())` and
  `scrollToPosition<VH>(pos)` from `espresso-contrib` — do **not** match off-screen rows directly.
- **Espresso-Intents**: wrap with `Intents.init()`/`intended(hasComponent(…))` and `intending(…)` to
  stub results for launched Activities.
- Async: never `Thread.sleep`. Register an **`IdlingResource`** (via `IdlingRegistry`) so Espresso
  waits for real work; it already idles on the main looper and `AsyncTask` pool.

## Fragment & Activity scenarios

Test a Fragment in isolation with **`FragmentScenario`**:
`launchFragmentInContainer<MyFragment>(themeResId = R.style.Theme_App)` — pass a **test theme** that
descends from a Material/AppCompat parent or inflation of Material views throws. Use
`ActivityScenario.launch<T>()` for whole-screen/navigation flows; drive lifecycle with
`moveToState(…)` and read results via `onActivity { }`. Prefer scenarios over the deprecated
`*TestRule` classes.

## Robolectric, Hilt & instrumented/E2E

- **Robolectric** runs View/resource/lifecycle and framework classes (SQLite, `Context`, resources)
  on the **JVM** (`test/`, no emulator) — fast feedback for Fragments, adapters, DAO/parsing; keep
  genuinely device-, timing-, or GPU-sensitive coverage in instrumented Espresso.
- **Hilt tests**: `@HiltAndroidTest` + `@get:Rule HiltAndroidRule(this)`, launched via a
  `HiltTestApplication` (custom `AndroidJUnitRunner`). Swap production modules with test doubles using
  **`@TestInstallIn`** (replaces a module app-wide) or `@UninstallIn` + `@BindValue` for one test.
- Run instrumented suites on **Gradle Managed Devices** (`./gradlew pixel6api34DebugAndroidTest`) for
  reproducible CI, or a local emulator. **Maestro** (flow YAML) or **UI Automator** for cross-app E2E.

## Anti-patterns

- Hardcoded `Dispatchers.IO`/`Dispatchers.Main` in production code, leaving tests flaky or hung.
- `Thread.sleep`/polling loops instead of `runTest` virtual time or an `IdlingResource`.
- `launchFragmentInContainer` without a Material/AppCompat `themeResId` — cryptic inflation crashes.
- Matching off-screen RecyclerView rows directly instead of `RecyclerViewActions`.
- Putting fast ViewModel/logic tests in `androidTest/`, paying emulator cost for no framework need.

## Checklist

- [ ] Logic tested on JVM with `runTest` + injected `TestDispatcher`; `Dispatchers.Main` swapped via a rule
- [ ] Flows asserted with Turbine; repositories faked, MockK reserved for interaction checks
- [ ] Fragment tests use `FragmentScenario` with an explicit Material test theme; Espresso covers RecyclerView via `RecyclerViewActions` and async via `IdlingResource`
- [ ] Hilt doubles via `@TestInstallIn`/`@BindValue` through a custom runner; instrumented suite runs on a Managed Device in CI
