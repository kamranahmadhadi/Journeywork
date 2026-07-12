
# Animations & Gestures (Compose)

> **Kotlin Multiplatform (Compose) supplement** to `skills/animations-gestures/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Compose animation APIs**: `animate*AsState`, `Animatable`, `updateTransition`, `AnimatedVisibility`/`AnimatedContent`, `rememberInfiniteTransition`. They run on the Compose frame clock — no separate worklet runtime needed.
- **Gestures**: `Modifier.pointerInput { detectTapGestures / detectDragGestures / detectTransformGestures }`, plus `Modifier.draggable`/`transformable`/`clickable`.

## Standards (why: jank-free 60fps)

- Prefer **deferred state reads** so animation doesn't recompose every frame: drive an `Animatable` from a coroutine and read it in a lambda modifier (`Modifier.offset { IntOffset(x, y) }`, `Modifier.graphicsLayer { ... }`) — these read in the layout/draw phase, skipping recomposition.
- Animate cheap properties (translation/alpha/scale via `graphicsLayer`), not layout-thrashing ones, in hot paths.
- Respect reduced-motion (query the platform setting via `expect`/`actual`); provide static fallbacks.
- For the game: token movement = an `Animatable<Offset>` (or an animated route index) launched in a coroutine, snapped to the board's `cellSize` (see game-engine — never pre-round).

## Anti-patterns

- Updating `mutableStateOf` every frame to drive an animation (recomposition storm) instead of `Animatable` + deferred reads.
- Animating `Modifier.size`/padding every frame instead of `graphicsLayer` transforms.
- Ignoring reduced-motion preferences.

## Checklist

- [ ] Animations via Compose APIs on the frame clock
- [ ] State reads deferred to layout/draw (lambda modifiers / `graphicsLayer`)
- [ ] Reduced-motion fallback
- [ ] Gestures via `pointerInput`/`draggable`, not manual touch math
