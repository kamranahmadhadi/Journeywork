# UI Design System (React, web)

> **React (web) supplement** to `skills/ui-design-system/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Tokens & theming

- Tokens are **CSS custom properties** on `:root` — color (semantic: `--color-surface`,
  `--color-primary`), spacing scale, radii, typography, motion durations. CSS-native means DevTools
  inspectability, zero runtime, and theming by swapping variable values.
- **Dark mode**: default from `prefers-color-scheme`, user override via `data-theme` on `<html>`
  (persisted; applied in a pre-hydration inline script to avoid the wrong-theme flash). Components
  read semantic tokens and never know which theme is active. Set `color-scheme` so native controls
  match.

## Styling approach (pick ONE, record it)

- **Tailwind CSS v4** (CSS-first config; tokens as `@theme` variables) — the current mainstream
  default, pairs with **shadcn/ui** (copy-in components over Radix primitives) for accessible
  headless behavior you own and restyle.
- **CSS Modules + tokens** — zero-dependency, fine for smaller apps.
- Runtime CSS-in-JS (styled-components/emotion) is in maintenance-mode culturally and fights RSC
  (runtime styles can't render server-side cleanly) — avoid for new apps; if you want css-in-ts,
  use a zero-runtime compiler (vanilla-extract, Panda).

## Primitives

- Build `Button`, `TextField`, `Card`, `Dialog`, `Sheet` on **accessible primitives** (Radix /
  React Aria / Base UI — or shadcn's prebuilt copies) — focus trapping, ARIA, keyboard handling are
  the hard 80% you shouldn't hand-roll.
- Stateless, variants via props mapped to tokens (`cva`/variant maps); document in Storybook (or
  Ladle) for both themes.
- React 19: ref is a normal prop — no `forwardRef` wrappers in new primitives.

## Anti-patterns

- Hex values and magic pixel numbers in feature code instead of tokens.
- Hand-rolled dropdown/modal/tooltip behavior (keyboard + ARIA always end up broken).
- Two styling systems mixed; theme flash from client-only theme resolution.
