# Accessibility (Compose semantics + TalkBack)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/accessibility/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The semantics tree is what assistive tech reads

TalkBack, Switch Access, and testing all traverse Compose's **semantics tree**, not your composable tree. Shape it with `Modifier.semantics { }`: set `contentDescription`, `role` (`Role.Button`, `Role.Checkbox`…), and dynamic `stateDescription` ("selected", "3 unread"). Prefer the params M3 components already expose (e.g. `Icon(contentDescription = …)`) over a bare modifier.

## Decorative vs meaningful

`contentDescription = null` for anything purely decorative or already described by adjacent text — that removes it from the tree so TalkBack doesn't announce noise. Give a real, localized description (via `stringResource`) only to images/icons that carry information. An icon-only button always needs one.

## Touch targets: 48dp minimum

Every interactive element needs ≥48dp. Compose's M3 controls apply `minimumInteractiveComponentSize()` themselves, but custom clickables and small `IconButton`s often don't — add it or size the target up. A 24dp icon inside a 48dp touch area is correct; a 24dp clickable is not.

## Grouping and headings

Merge related nodes so TalkBack reads a row as one item: `Modifier.semantics(mergeDescendants = true) { }` (list rows, cards). Use `Modifier.clearAndSetSemantics { }` when children produce redundant/confusing output and you want to replace it wholesale. Mark section titles with `Modifier.semantics { heading() }` so users can jump by heading.

## `testTag` is for tests, not a11y

`Modifier.testTag("submit")` is invisible to TalkBack — it only exists for `composeTestRule.onNodeWithTag`. Never rely on it for accessibility; use `contentDescription`/`stateDescription` for what users hear.

## Honor font scale and don't encode meaning in color

Size all text in `sp` and let it scale — never cap or convert to `dp` to "protect" a layout; fix the layout to reflow instead (nonlinear font scaling landed in Android 14 / API 34). Meet WCAG contrast on your `ColorScheme`, and never convey state (error, success, required) by color alone — pair it with an icon, label, or `stateDescription`.

## Verify on-device

Static reasoning misses real issues. Turn on **TalkBack** and swipe through every screen; run **Accessibility Scanner** (Play Store) for target-size and contrast flags. `printToLog()` on a semantics node dumps the tree for debugging.

## Anti-patterns

- Icon-only buttons with no `contentDescription` (TalkBack says "button, unlabeled").
- Decorative images with a non-null description, flooding TalkBack.
- Custom `Modifier.clickable` targets under 48dp with no `minimumInteractiveComponentSize`.
- Capping font scale or using `dp`/hardcoded text sizes so large-font users get clipped text.
- Signaling errors/required fields with red color only; treating `testTag` as a label.

## Checklist

- [ ] Meaningful images/icons have localized descriptions; decorative ones are `null`
- [ ] Interactive targets ≥48dp; rows merged, titles marked `heading()`
- [ ] Text in `sp` and legible at max font scale; state never color-only
- [ ] Verified with TalkBack and Accessibility Scanner on a device/emulator
