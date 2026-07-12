---
name: accessibility
description: Accessibility (a11y) for any app — screen readers, roles, labels, focus, contrast, and touch/click targets. Use when building UI or auditing a screen. Consult whenever creating interactive elements.
---

# Accessibility

## Essentials (why: usable by everyone + store/legal expectations)

- Every interactive element exposes a **role + clear label + state** through the platform's
  semantics system (semantic HTML/ARIA on web, semantics modifiers/accessibility props on mobile).
  Prefer semantic components that set the role for you; add labels for icon-only controls.
- **Target sizes** meet the platform minimum (44pt iOS / 48dp Android / WCAG 2.2's 24px floor on
  web) — rely on the framework's minimum-target helpers; don't shrink below them.
- Maintain **WCAG AA contrast**; don't rely on color alone to convey meaning.
- Use scalable text units and support the user's font scaling — no hardcoded sizes that clip.
- Manage **focus/traversal order** and announce important dynamic changes (live regions / polite
  announcements); set explicit reading order for complex layouts.
- Respect reduced-motion (see animations-gestures).
- Mark decorative elements as hidden from the accessibility tree; merge related nodes so a card
  reads as one item, not five fragments.

## Testing

- Run the platform screen reader (VoiceOver, TalkBack, NVDA) on key flows.
- Assert accessible names/roles in UI tests — querying by role/label doubles as an a11y check.

## Anti-patterns

- Icon-only buttons with no accessible label.
- Color-only error/success signaling.
- Decorative images/elements left in the accessibility tree.

## Checklist

- [ ] Roles + labels + state on interactive elements
- [ ] Targets meet the platform minimum; contrast AA
- [ ] Font scaling supported
- [ ] Tested with the platform screen reader

## Stack-specific notes

Everything above applies to any stack. Before building UI, check `tech/<stack>/accessibility.md` in
this same `.claude` directory (e.g. `tech/kotlin-multiplatform/accessibility.md`) and read it if it
exists — it holds the stack's semantics APIs. Add new stack-specific lessons there, not here.
