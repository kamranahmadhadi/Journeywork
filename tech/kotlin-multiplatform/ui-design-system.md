
# Design System (Compose Multiplatform)

> **Kotlin Multiplatform (Compose) supplement** to `skills/ui-design-system/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Tokens first (why: one source of truth, easy theming)

Define tokens in `ui/theme/`: color, spacing scale, radii, typography, motion durations. Build on
Material 3 `MaterialTheme` (`ColorScheme`, `Typography`, `Shapes`) for light + dark, and expose
**custom tokens** (spacing, custom colors) via a `CompositionLocal` (`LocalSpacing`, `LocalAppColors`)
provided by your `AppTheme { }` wrapper.

## Primitives

Build a small, composable set: `AppText`, `AppButton`, `AppTextField`, `AppCard`, `AppSheet`, `Icon`.

- **Stateless** and presentational — state hoisted, no business logic, no data fetching, no navigation, no ViewModel.
- Variants via parameters/enums (`variant`, `size`, `tone`) mapped to tokens.
- Provide `@Preview`s (Compose Multiplatform `@Preview`) for both themes.

## Styling

- Style from `MaterialTheme.*` and your token `CompositionLocal`s only — no hardcoded hex or magic `dp`.
- Assets/strings via Compose resources (`org.jetbrains.compose.resources`: `Res.drawable.*`, `Res.string.*`).
- Respect dark mode and platform conventions automatically.

## Anti-patterns

- Hardcoded colors/spacing scattered across screens.
- "God composables" with dozens of boolean parameters.
- Business logic or state ownership creeping into primitives.

## Checklist

- [ ] Tokens defined for color/space/type/radius/motion
- [ ] Light + dark supported via Material 3
- [ ] Primitives are stateless + token-driven, with `@Preview`s
- [ ] No hardcoded style values in features
