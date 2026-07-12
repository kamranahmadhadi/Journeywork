
# Accessibility (Compose)

> **Kotlin Multiplatform (Compose) supplement** to `skills/accessibility/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Essentials (why: usable by everyone + store/legal expectations)

- Every interactive composable: a role + a clear label + state, via `Modifier.semantics { role = …; stateDescription = … }` (`clickable`/`toggleable` already set role; add `contentDescription`/`stateDescription`).
- Touch targets ≥ 48dp — rely on `minimumInteractiveComponentSize()` / Material components; don't shrink below it. (iOS HIG minimum is 44pt.)
- Maintain text contrast (WCAG AA); don't rely on color alone to convey meaning.
- Use `sp` for text and support font scaling — don't hardcode pixel sizes that clip.
- Manage focus/traversal order and announce important changes (a `liveRegion` semantics property); set explicit reading order for complex layouts with `Modifier.semantics { isTraversalGroup = true; traversalIndex = … }`.
- Respect reduced-motion (see animations-gestures).
- Mark decorative elements with `contentDescription = null` / `clearAndSetSemantics {}` so they don't steal focus; merge related nodes with `Modifier.semantics(mergeDescendants = true)`.

## Testing

- Run TalkBack (Android) and VoiceOver (iOS) on key flows.
- Assert accessible names in Compose UI tests (`onNodeWithContentDescription`, `onNodeWithText`, role matchers) — this doubles as an a11y check.

## Anti-patterns

- Icon-only buttons with no `contentDescription`.
- Color-only error/success signaling.
- Decorative images/elements left in the semantics tree.

## Checklist

- [ ] Roles + labels + state on interactive composables
- [ ] Targets ≥ 48dp, contrast AA
- [ ] Font scaling supported (`sp`)
- [ ] Tested with TalkBack + VoiceOver
