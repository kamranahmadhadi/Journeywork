---
name: animations-gestures
description: Animations and gestures for any app. Use for smooth animations, swipes, drag, transitions, and anything that must run at the display's frame rate. Consult whenever building motion or touch interactions.
---

# Animations & Gestures

## Stack

Use the framework's animation primitives (its animated values, transitions, and frame clock) and its
gesture system (tap/drag/transform recognizers). Don't hand-roll frame loops or touch math the
framework already provides.

## Standards (why: jank-free motion at the display frame rate)

- **Never drive an animation by pushing state through the render cycle every frame** — that
  re-renders the world at 60–120fps. Use the framework's animated-value mechanism, which updates in
  the draw/layout/compositor phase and skips re-rendering (deferred reads, animated styles,
  compositor-driven transitions — per stack).
- Animate **cheap properties** (transform: translate/scale/rotate, opacity) in hot paths, not
  layout-affecting ones (size, padding) that force re-layout every frame.
- Respect the user's **reduced-motion** setting: query it via the platform API and provide static or
  minimal fallbacks.
- Interruptibility: animations driven by animated values can be retargeted mid-flight; hard-coded
  fire-and-forget sequences can't — prefer the former for interactive motion.

## Anti-patterns

- Updating observable state every frame to drive an animation (re-render storm).
- Animating layout properties every frame instead of transforms/opacity.
- Ignoring reduced-motion preferences.
- Manual touch math where the framework has gesture recognizers.

## Checklist

- [ ] Animations run on the framework's frame clock / animated values
- [ ] Hot-path animations touch only transform/opacity
- [ ] Reduced-motion fallback
- [ ] Gestures via the framework's gesture system

## Stack-specific notes

Everything above applies to any stack. Before animating, check
`tech/<stack>/animations-gestures.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/animations-gestures.md`) and read it if it exists — it holds the stack's
animation APIs and gotchas. Add new stack-specific lessons there, not here.
