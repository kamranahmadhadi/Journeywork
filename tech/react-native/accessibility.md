# Accessibility (React Native)

> **React Native supplement** to `skills/accessibility/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Essentials

- Interactive elements get `accessibilityRole` (`button`, `link`, `header`, …),
  `accessibilityLabel` (what it is), and `accessibilityState` (`{ disabled, selected, checked }`).
  `accessibilityHint` only when the outcome isn't obvious from the label.
- Group with `accessible={true}` on a container to merge children into one focusable node (a card
  reads as one item); mark decorative images `accessible={false}` /
  `importantForAccessibility="no-hide-descendants"`.
- **Targets**: minimum 44pt/48dp — pad the touchable, or extend with `hitSlop` when the visual must
  stay small.
- **Font scaling**: `allowFontScaling` defaults to true — don't turn it off; design layouts that
  survive large text, and use `maxFontSizeMultiplier` (sparingly) where truncation is unavoidable.
- **Announcements**: `AccessibilityInfo.announceForAccessibility()` for important async changes;
  `accessibilityLiveRegion="polite"` on Android for self-updating views.
- **Reduced motion**: `AccessibilityInfo.isReduceMotionEnabled()` /
  Reanimated's `useReducedMotion()` — provide static fallbacks.

## Testing

- React Native Testing Library queries double as a11y checks: `getByRole('button', { name: … })`
  and `getByLabelText` fail if semantics are missing — prefer them over `getByTestId`.
- Manual pass with VoiceOver (iOS) and TalkBack (Android) on key flows; both are non-negotiable
  before release.
- Xcode Accessibility Inspector audits the iOS build.

## Anti-patterns

- Icon-only `Pressable` with no `accessibilityLabel`.
- `accessibilityLabel` restating visible text with different wording (breaks voice control).
- Disabling font scaling app-wide because one screen clips.
- Color-only error/success signaling.
