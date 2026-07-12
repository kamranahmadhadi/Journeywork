# Animations & Gestures (Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/animations-gestures/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pick the API by control needed (why: they escalate in power and cost)

- `animate*AsState` (`animateFloatAsState`, `animateColorAsState`, `animateDpAsState`) — one value reacting to a state change. The default reach-for.
- `updateTransition` — several values that must animate **together** off one driver (e.g. color + size + offset per selection state).
- `Animatable` — imperative/gesture-driven: `snapTo` to jump, `animateTo`/`animateDecay` inside a coroutine; the only choice for fling-to-settle.
- `AnimatedVisibility` (enter/exit) and `AnimatedContent` (swap between values with a `transitionSpec`) for content changes.
- `rememberInfiniteTransition` for looping ambient motion (pulses, shimmers) — never a manual `while` loop.

## Animate in `graphicsLayer`, and read state deferred

For transform/alpha animation, prefer `Modifier.graphicsLayer { }` over layout modifiers — it mutates in the draw phase and skips re-layout. Crucially, use the **lambda** form and read the animated value *inside* it so the read happens at draw, not composition — that keeps recomposition from running every frame:

```kotlin
val offset by animateDpAsState(target)
Modifier.graphicsLayer { translationX = offset.toPx() }   // deferred read: draw-phase only
```

Reading `offset` into a layout `Modifier.offset(x = offset)` instead recomposes each frame.

## Gestures via `pointerInput`

Handle raw input with `Modifier.pointerInput(keys) { … }` and the `detect*` helpers: `detectTapGestures` (tap/double/long-press), `detectDragGestures` (drag), `detectTransformGestures` (pan/zoom/rotate). Drive an `Animatable` from the gesture, then `animateDecay`/`animateTo` on release to settle. Key `pointerInput` on the state it captures, or it holds a stale closure.

## Coordinate with scroll

Wire nested scrollable/collapsing UI (collapsing toolbars, pull-behaviors) through `Modifier.nestedScroll(connection)` rather than intercepting touches manually. For a `TopAppBar`, use the M3 `scrollBehavior` + `nestedScrollConnection` it provides.

## Respect reduced motion

Users can lower or disable animations system-wide (Settings → Developer/Accessibility → animator duration scale). Check it and cut to instant/simple transitions when scaled to 0:

```kotlin
val scale = Settings.Global.getFloat(resolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f)
```

## Anti-patterns

- Animating layout position via `Modifier.offset { }`/size when `graphicsLayer` would do — needless recomposition/relayout.
- Reading an animated value at composition instead of inside the `graphicsLayer`/draw lambda.
- Manual `while(true){ delay() }` loops instead of `rememberInfiniteTransition`.
- Forgetting the `pointerInput` key, so the gesture block captures stale state.
- Ignoring animator duration scale — motion-sensitive users get full animations anyway.

## Checklist

- [ ] Simplest sufficient API chosen (`animate*AsState` → `updateTransition` → `Animatable`)
- [ ] Transform/alpha animation runs in `graphicsLayer` with a deferred (lambda) read
- [ ] Gestures use `pointerInput` + `detect*`, correctly keyed; scroll via `nestedScroll`
- [ ] Reduced-motion / animator duration scale respected
