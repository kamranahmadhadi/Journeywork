
# Navigation (Compose Navigation, multiplatform)

> **Kotlin Multiplatform (Compose) supplement** to `skills/navigation/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

`org.jetbrains.androidx.navigation:navigation-compose` (the official default, 2.9.x line) — the
multiplatform port of Jetpack Navigation. A single `NavHost` lives in `app/`. It pairs with the
AndroidX Lifecycle/ViewModel libraries already in this project. (Decompose/Voyager only with written
justification — see CLAUDE.md.)

> **Navigation 3** (`org.jetbrains.androidx.navigation3:navigation3-ui`) is JetBrains' ground-up
> redesign — a user-owned back stack (`rememberNavBackStack`/`NavDisplay`), `NavKey` destinations,
> adaptive multi-pane layouts. It is **alpha and not recommended for production** — stay on
> `navigation-compose` for now and revisit when it stabilizes.

## Type-safe routes (why: catch wrong args at compile time)

Routes are `@Serializable` classes/objects; navigate with the value, read args with `toRoute()`.

```kotlin
@Serializable data object Home
@Serializable data class Game(val matchId: String)

NavHost(navController, startDestination = Home) {
    composable<Home> { HomeScreen(onPlay = { navController.navigate(Game(it)) }) }
    composable<Game> { entry -> GameScreen(entry.toRoute<Game>().matchId) }
}
```

Scope a `ViewModel` to the nav entry inside the `composable` so it survives recomposition and clears
with the back stack. **In common code you must supply an initializer** — `viewModel { GameViewModel(...) }`
or Koin's `koinViewModel()`; a no-arg `viewModel()` fails on non-JVM targets (no reflective instantiation).

## Patterns

- **Auth gating**: switch the start destination / nested graph based on auth state at the `NavHost` level — don't guard inside screens.
- **Deep linking**: declare `deepLinks = listOf(navDeepLink { uriPattern = … })` on the `composable`, and register the scheme per platform — Android intent filters in `AndroidManifest.xml`; iOS `CFBundleURLTypes` in `Info.plist`. **KMP reality:** only Android auto-delivers the URI into the graph; on iOS/desktop you route it yourself — a shared `ExternalUriHandler` singleton fed by the platform entry point, with a `DisposableEffect` listener that calls `navController.navigate(...)`. Always validate the incoming URI/args (untrusted input — see security).
- **Tabs**: keep tab destinations independent; share state via DI-provided holders, not nav args.

## Anti-patterns

- Passing large/non-serializable objects as route args — pass IDs and load from a repository/holder.
- Conditional navigation logic scattered across composables instead of one `NavHost` decision.
- Stringly-typed routes instead of `@Serializable` types.

## Checklist

- [ ] Routes are `@Serializable`; `NavHost` typed
- [ ] Auth flow gated at the graph level
- [ ] Deep-link args validated
- [ ] Only IDs/serializable data in route args
