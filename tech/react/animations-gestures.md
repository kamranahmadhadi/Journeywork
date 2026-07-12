# Animations & Gestures (React, web)

> **React (web) supplement** to `skills/animations-gestures/SKILL.md`. Read the generic skill
> first. Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack (in escalation order — stop at the first level that suffices)

1. **CSS transitions/animations** — hover, focus, expand, fades. Zero JS, compositor-friendly,
   automatically off-main-thread for `transform`/`opacity`.
2. **View Transitions API** — page/route transitions and shared-element morphs
   (`document.startViewTransition`; router integrations exist). Progressive enhancement: it
   no-ops where unsupported — don't gate correctness on it.
3. **Motion (framer-motion) or react-spring** — orchestrated/interruptible/gesture-driven
   animation, layout animations, drag. One library, not both.
4. **Web Animations API (WAAPI)** directly for imperative one-offs without a library.

## Standards

- Animate **`transform` and `opacity`** — compositor properties. Animating `width`/`height`/
  `top`/`margin` forces layout every frame; if a size must animate, measure and transform (FLIP —
  which is what Motion's `layout` prop does for you).
- Never `setState`-per-frame via rAF loops to drive motion — that renders the world at 60fps+.
  React drives *what* animates; CSS/WAAPI/Motion's animation loop drives the frames.
- **`prefers-reduced-motion`**: honor it globally — a CSS media-query kill switch for CSS
  animations + Motion's `useReducedMotion` for JS-driven ones. Replace motion with opacity fades,
  don't just delete feedback.
- Exit animations need mounted elements: `<AnimatePresence>` (Motion) or View Transitions;
  conditional-render removal skips the exit.

## Gestures

Use **Pointer Events** (unified mouse/touch/pen — `setPointerCapture` for drags), or Motion's
drag/`@use-gesture` for spring-physics interactions. `touch-action` CSS to stop scroll fighting a
drag surface. Every gesture needs a keyboard/click equivalent (accessibility).

## Anti-patterns

- jQuery-era layout-property animation (`top`/`left` tweens) instead of transforms.
- Scroll-linked effects via scroll listeners + setState (use CSS scroll-driven animations or an
  IntersectionObserver).
- Ignoring reduced-motion; parallax-heavy pages with no off switch.
