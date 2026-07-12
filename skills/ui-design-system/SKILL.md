---
name: ui-design-system
description: Design tokens, theming, dark mode, and reusable UI primitives for any app. Use when building shared components, setting up theming, or ensuring visual consistency. Consult before styling anything or creating a shared component.
---

# UI Design System

## Tokens first (why: one source of truth, easy theming)

Define tokens before components: color, spacing scale, radii, typography, motion durations. Build on
the platform's theming system (Material theme, CSS custom properties, design-token files) and expose
**semantic tokens** (`surface`, `primary`, `spacing.md`) rather than raw values. Support light +
dark from day one — components read tokens, so themes swap without touching components.

## Primitives

Build a small, composable set: `AppText`, `AppButton`, `AppTextField`, `AppCard`, `AppSheet`, `Icon`
(names per stack convention).

- **Stateless** and presentational — state hoisted to the caller; no business logic, no data
  fetching, no navigation, no state-holder access inside.
- Variants via parameters/props (`variant`, `size`, `tone`) mapped to tokens — not copy-pasted
  component forks.
- Provide previews/stories (framework previews, Storybook) for both themes.

## Styling

- Style from theme tokens only — no hardcoded hex values or magic pixel/dp numbers in features.
- Assets and strings go through the platform's resource system, not inline literals.
- Respect dark mode and platform conventions automatically.

## Anti-patterns

- Hardcoded colors/spacing scattered across screens.
- "God components" with dozens of boolean parameters.
- Business logic or state ownership creeping into primitives.

## Checklist

- [ ] Tokens defined for color/space/type/radius/motion
- [ ] Light + dark supported via the platform theming system
- [ ] Primitives are stateless + token-driven, with previews
- [ ] No hardcoded style values in features

## Stack-specific notes

Everything above applies to any stack. Before theming, check `tech/<stack>/ui-design-system.md` in this
same `.claude` directory (e.g. `tech/kotlin-multiplatform/ui-design-system.md`) and read it if it
exists — it holds the stack's theming APIs and conventions. Add new stack-specific lessons there,
not here.
