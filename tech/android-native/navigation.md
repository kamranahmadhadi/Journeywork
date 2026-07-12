# Navigation (Navigation Compose, type-safe routes)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/navigation/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## One NavHost, type-safe routes (why: no stringly-typed args)

Use **`androidx.navigation:navigation-compose`** with a single `NavHost` per navigation surface. Since **Navigation 2.8**, define routes as `@Serializable` classes/objects and navigate by instance — no route-string templates, no manual arg encoding:

```kotlin
@Serializable data object Home
@Serializable data class Detail(val id: String)

NavHost(navController, startDestination = Home) {
    composable<Home> { HomeScreen(onOpen = { navController.navigate(Detail(it)) }) }
    composable<Detail> { entry ->
        val args = entry.toRoute<Detail>()   // typed, no bundle keys
        DetailScreen(id = args.id)
    }
}
```

Keep the graph in `:app` (or route contracts in a shared module for multi-module); features expose a `NavGraphBuilder.xFeature()` extension rather than referencing each other.

## ViewModel scoping & back-stack ops

- Get the screen's ViewModel with **`hiltViewModel()`** inside the `composable<T>` lambda — it's scoped to that `NavBackStackEntry` and cleared when the entry pops. Don't hoist it to the Activity.
- For state shared by a subgraph (a multi-step flow), scope one ViewModel to the **parent nav entry**: `hiltViewModel(navController.getBackStackEntry(FlowRoute))`.
- Control the stack explicitly: `launchSingleTop = true` to avoid duplicate destinations; `popUpTo(Home) { inclusive = false }` to clear intermediate entries (e.g. after login).

## Auth gating

Gate at the **graph / start-destination** level, not with mid-screen redirects. Choose the start destination (or a nested auth graph) from the session state, and on sign-in `navigate(Home) { popUpTo(Login) { inclusive = true } }` so back doesn't return to the login screen.

## Deep links & App Links

Attach `navDeepLink { uriPattern = "https://example.com/detail/{id}" }` to the `composable`, and declare a matching `<intent-filter>` in `AndroidManifest.xml`. Use `android:autoVerify="true"` for verified **App Links** (opens your app without a chooser) backed by the `assetlinks.json` on your domain.

**Always validate incoming args** — a deep link is untrusted external input. Check the `id` exists / is well-formed and route to an error/not-found state rather than crashing or issuing an unbounded query.

## Nav3 (not yet)

Navigation 3 (`androidx.navigation3` — `rememberNavBackStack`, `NavDisplay`, back stack as observable state you own) is a ground-up redesign but is **alpha** as of mid-2026. Note it for greenfield planning; ship production apps on stable Navigation Compose 2.x.

## Anti-patterns

- Hand-built route strings and `arguments = listOf(navArgument(...))` when type-safe `@Serializable` routes are available.
- Passing whole objects through nav args — pass an ID and re-fetch; the back stack is state you don't want to bloat.
- Multiple `NavController`s / nested `NavHost`s for what is one flow.
- Trusting deep-link args without validation (crashes, injection into queries).
- Redirect-on-compose auth checks that flash the protected screen before bouncing.
- Hoisting screen ViewModels to the Activity, defeating per-destination scoping and cleanup.

## Checklist

- [ ] Single `NavHost`; routes are `@Serializable`, read via `toRoute<T>()`
- [ ] ViewModels obtained with `hiltViewModel()`, scoped to the nav entry (or parent for flows)
- [ ] Deep links declared in the manifest with `autoVerify`; incoming args validated
- [ ] Auth gated at the graph level; `launchSingleTop`/`popUpTo` manage the back stack
