# Navigation (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/navigation/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The graph and the host

Screens and their transitions live in a resource graph, `res/navigation/nav_graph.xml`:
`<fragment>` nodes (one per destination), `<action>` edges, typed `<argument>`s, and `<deepLink>`s.
The `Activity` layout hosts a `NavHostFragment` bound to that graph; it renders the current
destination and manages the back stack.

```xml
<androidx.fragment.app.FragmentContainerView
    android:id="@+id/nav_host"
    android:name="androidx.navigation.fragment.NavHostFragment"
    app:navGraph="@navigation/nav_graph"
    app:defaultNavHost="true"
    android:layout_width="match_parent" android:layout_height="match_parent" />
```

Navigate from a destination with `findNavController()`; pop/back is automatic, and the system Back
button unwinds the graph. Large apps split into nested graphs (`<navigation>`) or `<include>`d
feature graphs to keep the file legible.

## Safe Args — type-safe destinations

Apply the `androidx.navigation.safeargs.kotlin` plugin (see `foundations.md`). It generates a
`…Directions` class per source destination and a `…Args` class per destination with arguments, so
you pass and read arguments without stringly-typed `Bundle` keys. Declare complex payloads as
`@Parcelize` classes (via `kotlin-parcelize`) and reference them in `<argument app:argType>`.

```kotlin
val action = ListFragmentDirections.toDetail(userId = id)
findNavController().navigate(action)
// in DetailFragment:
private val args: DetailFragmentArgs by navArgs()
```

## Back stack control

Pass a `NavOptions` (or the `<action>`'s `app:popUpTo` / `app:popUpToInclusive`) to shape the stack
— e.g. after login, pop the auth flow so Back doesn't return to it. `app:launchSingleTop` avoids
duplicate destinations. Prefer declaring pop behavior on the `<action>` in XML over imperative
code so the flow is visible in the graph.

## Deep links and App Links

Add `<deepLink app:uri="https://example.com/user/{id}">` to a destination, then a `<nav-graph>`
reference in the manifest's `<activity>` so the intent filters are generated. Set `autoVerify` for
verified **App Links**. Incoming deep-link arguments are **untrusted input** — validate them (range,
existence, auth) in the ViewModel before acting, and route to a safe destination on failure.

## Menus and auth gating

Wire a `BottomNavigationView`/`NavigationView`/toolbar to the controller with
`NavigationUI.setupWithNavController(...)` (also `setupActionBarWithNavController` +
`onSupportNavigateUp()` for the Up button) so selection, titles, and Up state track the graph. Gate
authenticated areas by choosing the **start destination** / swapping the graph
(`navController.setGraph(...)` or `graph.setStartDestination(...)`) at launch — not by an if/else
buried in a Fragment.

## Anti-patterns

- Manual `FragmentTransaction`/`replace()` calls or a home-grown back stack instead of the Navigation Component.
- Stringly-typed `Bundle` args instead of Safe Args (`Directions`/`Args`).
- Imperative pop logic scattered in Fragments instead of `popUpTo`/`NavOptions` on the `<action>`.
- Trusting deep-link arguments without validation; deep links declared but not mirrored in the manifest.
- Manually syncing bottom-nav/drawer selection instead of `NavigationUI.setupWithNavController`.

## Checklist

- [ ] Graph in `res/navigation/`; a `NavHostFragment` hosts it; navigation goes through `findNavController()`
- [ ] Safe Args plugin on; args passed via `Directions`/`navArgs`, complex types `@Parcelize`
- [ ] Back stack shaped with `popUpTo`/`NavOptions`; deep links wired in manifest + args validated
- [ ] Bottom-nav/drawer/Up wired via `NavigationUI`; auth gated by start destination / graph swap
