# Accessibility (React, web)

> **React (web) supplement** to `skills/accessibility/SKILL.md`. Read the generic skill first.
> Baseline: current stable React, WCAG 2.2 AA.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Semantic HTML first, ARIA second

- The first rule of ARIA: don't use ARIA when an element does it natively. `<button>`, `<a href>`,
  `<label>`, `<nav>`, `<main>`, `<h1>–<h6>` give role, keyboard behavior, and focus for free. A
  `div onClick` needs role + tabIndex + Enter/Space handlers to badly imitate a button.
- Heading hierarchy is the screen-reader's table of contents — one `<h1>` per page, no level skips.
- Icon-only buttons: `aria-label`. Decorative images: `alt=""`. Meaningful images: real alt text.

## SPA-specific duties (the part static-site checklists miss)

- **Route changes**: move focus to the new content or `<h1>` and update `document.title` (React 19
  can render `<title>` in components). A silent client-side navigation is invisible to screen
  readers.
- **Focus management**: dialogs/sheets trap focus and restore it on close (use Radix/React
  Aria primitives — see ui-design-system.md); never `outline: none` without a `:focus-visible`
  replacement.
- **Async updates**: announce toasts/validation/loading completion via live regions
  (`role="status"` / `role="alert"`); render the region once, update its content.

## Standards

- WCAG 2.2 AA: contrast 4.5:1 text / 3:1 large-text-and-UI; **24×24px minimum targets**
  (44px comfortable); visible focus; no color-only signaling.
- Text in `rem`; layouts survive 200% zoom and text-only scaling.
- `prefers-reduced-motion` respected (see animations-gestures.md).
- Keyboard-walk every flow: all interactive elements reachable, order sensible, no traps.

## Testing

- **RTL queries as enforcement**: `getByRole('button', { name })` fails when semantics are missing —
  make it the default query and a11y regressions fail unit tests.
- **jest-axe / axe-core** on key screens (catches ~30–40% of issues — the automated floor, not the
  ceiling); Playwright + `@axe-core/playwright` in E2E.
- Manual: VoiceOver (Safari) or NVDA (Firefox/Chrome) on critical flows before release.

## Anti-patterns

- `div`/`span` click targets; `onClick` on non-interactive elements.
- `autoFocus` scattered around fighting the user; focus lost into the void after modal close.
- `aria-label` restating different text than what's visible (breaks voice control).
