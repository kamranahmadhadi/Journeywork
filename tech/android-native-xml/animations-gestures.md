# Animations & Gestures (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/animations-gestures/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Property animation: pick the smallest tool

For one or a few properties on a single view, use `ViewPropertyAnimator` — `view.animate()` — it batches
transforms and is the cheapest path.

```kotlin
binding.fab.animate().alpha(1f).translationY(0f).setDuration(200L).start()
```

Step up to `ObjectAnimator` when you need a named property, a custom interpolator, or reuse; coordinate
several with an `AnimatorSet` (`playTogether`/`playSequentially`). Prefer animating `translationX/Y`,
`alpha`, `scaleX/Y`, and `rotation` (why: these are handled on the render thread and don't trigger a
layout pass, unlike animating `width`/`height`/margins).

## Layout & transition animations

For automatic "animate the difference" when children are added/removed or visibility changes, set
`android:animateLayoutChanges="true"` on the container (backed by `LayoutTransition`). For a controlled
before→after within one screen, capture the change with the **Transitions API**:

```kotlin
TransitionManager.beginDelayedTransition(binding.root, AutoTransition())
binding.details.isVisible = !binding.details.isVisible
```

Across destinations, use **Fragment shared-element transitions**: give the two views a matching
`android:transitionName`, pass them via `FragmentNavigator.Extras` (Navigation) / `addSharedElement`, and
set enter/return transitions. Keep the transition names unique per pair.

## Complex & gesture-driven motion: MotionLayout

For choreographed, seekable, or drag-driven motion, use **MotionLayout** (a `ConstraintLayout` subclass)
described in a `MotionScene` XML: `ConstraintSet` start/end states plus `<Transition>` with `<OnSwipe>`
or `<OnClick>`. It keeps the animation declarative and interruptible instead of hand-rolled touch math.
Reserve it for genuinely complex cases — a simple fade is a `view.animate()` one-liner, not a scene file.

## Raw gestures & physics

For custom touch handling, feed `onTouchEvent`/`OnTouchListener` into a `GestureDetector` (tap,
long-press, scroll, fling) or `ScaleGestureDetector` (pinch-zoom) rather than decoding `MotionEvent`
math yourself. For motion that should feel physical, use `androidx.dynamicanimation`: `SpringAnimation`
for settle-to-target and `FlingAnimation` for momentum, which respect velocity instead of a fixed curve.

For lists, animate via the RecyclerView `ItemAnimator` (the `DefaultItemAnimator` handles add/remove/move)
and drive it with **`DiffUtil`**/`ListAdapter` so real changes animate — `notifyDataSetChanged` animates
nothing.

Always respect the system **animator duration scale**: users (and battery savers) can reduce or disable
animations, and the platform animators already honor it — don't force durations that ignore the setting.

## Anti-patterns

- Animating `width`/`height`/margins (triggers layout) instead of `translation`/`scale`/`alpha`.
- Hand-rolling drag/seek logic that MotionLayout's `<OnSwipe>` gives declaratively.
- Decoding raw `MotionEvent` coordinates instead of a `GestureDetector`/`ScaleGestureDetector`.
- `notifyDataSetChanged()` (kills item animations and rebinds everything) instead of `DiffUtil`.
- Fixed durations that ignore the animator duration scale / reduced-motion setting.

## Checklist

- [ ] Simple motion via `view.animate()`/`ObjectAnimator`; render-thread properties only
- [ ] Complex/gesture-driven motion in a MotionLayout `MotionScene`; shared elements via `transitionName`
- [ ] Custom touch handled through `GestureDetector`/`ScaleGestureDetector`; physics via `dynamicanimation`
- [ ] List changes animate through `DiffUtil`/`ItemAnimator`; animator duration scale respected
