# Animations & Gestures (React Native)

> **React Native supplement** to `skills/animations-gestures/SKILL.md`. Read the generic skill
> first. Baseline: current stable React Native, New Architecture.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **react-native-reanimated 4** — the standard. v4 is New-Architecture-only and splits worklets
  into **react-native-worklets** (its runtime dependency). Two APIs:
  - **CSS-style animations/transitions** (v4's declarative API) for simple enter/exit/property
    animations.
  - **Shared values + worklets** (`useSharedValue`, `useAnimatedStyle`, `withTiming`/`withSpring`)
    for gesture-driven and interruptible motion — runs on the UI thread, immune to JS-thread stalls.
- **react-native-gesture-handler 2** — the `Gesture.Pan()/Tap()/Pinch()` builder API composed with
  `GestureDetector`; requires `GestureHandlerRootView` at the app root (easy to forget — gestures
  silently no-op without it).
- Core `Animated` still exists (0.85 unified its internals) but new code uses Reanimated.

## Standards

- Never drive motion through React state per frame (`setState` in a loop / per-frame re-render) —
  that's the JS-thread jank machine. Shared values update the UI thread directly.
- Animate `transform` and `opacity` in hot paths; animating layout props (width/height/padding)
  forces re-layout every frame.
- Gesture + animation pairing: pan gesture writes to a shared value in `onUpdate` (a worklet),
  release hands off to `withSpring`/`withDecay` — fully interruptible.
- Respect `useReducedMotion()` from Reanimated with static fallbacks.

## Gotchas

- **Memory**: importing Reanimated raises app memory ~25–30% (a Hermes change that shipped with
  RN 0.85) even if unused — fine to accept, but don't also ship a second animation library.
- Worklets capture values at creation — read shared values inside worklets via `.value`; passing a
  stale JS closure in is the classic "animation uses old state" bug.
- Layout animations (`entering`/`exiting` presets) are great for lists but test on Android — verify
  behavior around list virtualization.

## Anti-patterns

- `setInterval`/`requestAnimationFrame` + `setState` animation loops.
- `useNativeDriver` cargo-culted advice from old core-`Animated` tutorials applied to Reanimated code.
- Gesture logic in JS-thread callbacks (`runOnJS` for every frame) instead of worklets.
