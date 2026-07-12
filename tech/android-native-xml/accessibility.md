# Accessibility (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/accessibility/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Labels & content descriptions

Every actionable non-text View (icon buttons, `ImageView`, `ImageButton`, `FloatingActionButton`)
needs an `android:contentDescription`. Purely **decorative** images get `android:contentDescription="@null"`
plus `android:importantForAccessibility="no"` so TalkBack skips them (why: an announced but meaningless
image is noise). Text-bearing views (`TextView`, `Button`, `TextInputEditText`) already expose their text.

Link a standalone label to its input with `android:labelFor` on the label pointing at the field's id, so
TalkBack reads the label when the field is focused. A `TextInputLayout`'s `android:hint` already labels
its inner field — don't double-label.

```xml
<TextView android:id="@+id/lblEmail" android:labelFor="@id/etEmail" android:text="@string/email" />
```

Use `android:importantForAccessibility` deliberately: `no` to drop redundant nodes, `noHideDescendants`
to hide an entire decorative subtree, `yes` to force-expose a custom view.

## Touch targets & focus

Interactive targets are **at least 48dp × 48dp**. Small glyphs: keep the icon visually small but pad the
hit area via `android:minWidth`/`android:minHeight` (or `android:padding`), or attach a `TouchDelegate`
to enlarge the touchable region beyond the drawn bounds.

Fix a broken reading/tab order with `android:nextFocusForward`, `android:nextFocusDown`, and siblings;
mark reachable controls `android:focusable="true"` (and `focusableInTouchMode` only where you truly need
keyboard-style focus). Group a compound cell so TalkBack reads it as one node with
`android:focusable="true"` + a single `contentDescription` on the container.

## Dynamic content, headings & font scale

Mark section titles with `android:accessibilityHeading="true"` so TalkBack users can jump between
headings. For regions that update without user action (inline validation, a live status line, search
results count), set `android:accessibilityLiveRegion="polite"` (or `assertive` for urgent) so the change
is announced automatically instead of silently.

Honor the user's font scale: size text in **`sp`** (never `dp`/`px`) and **do not cap** scaling with
`android:maxLines` traps or fixed-height containers that clip — let layouts grow. Support the system
"largest" font and display-size settings without truncation.

## Don't rely on color; verify

Never convey state through **color alone** — pair a red error border with an error message/icon, a
selected chip with a checkmark, an availability dot with text. Meet contrast minimums (4.5:1 body text).

Verify on device, not by inspection: turn on **TalkBack** and swipe through the whole flow, and run the
**Accessibility Scanner** app to catch small targets, missing labels, and low contrast. Wire the
`androidx.test.espresso.accessibility` checks into instrumented tests so regressions fail CI.

## Anti-patterns

- Icon-only buttons with no `contentDescription`; or a description on a decorative image (should be `@null`).
- 24dp tap targets with no padding/`TouchDelegate` to reach the 48dp minimum.
- Text in `dp`/`px`, or fixed-height views that clip at large font scales.
- Signaling errors/selection/status by color only, with no text or icon.
- Shipping without a single TalkBack pass or Accessibility Scanner run.

## Checklist

- [ ] Actionable views have `contentDescription`; decorative ones are `@null`/`importantForAccessibility=no`
- [ ] Touch targets ≥ 48dp; labels linked via `labelFor`; focus/reading order verified
- [ ] Text in `sp`, font scale honored (no clipping); state never conveyed by color alone
- [ ] Flow passes a TalkBack sweep and Accessibility Scanner; a11y checks run in instrumented tests
