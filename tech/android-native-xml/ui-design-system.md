# UI Design System (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/ui-design-system/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Themes vs styles — different jobs

They are not interchangeable. A **theme** (`themes.xml`) extends a `Theme.Material3.*` parent and
sets theme **attributes** that cascade to every widget below it — the design tokens:
`colorPrimary`, `colorOnPrimary`, `colorSurface`, `colorError`, `?attr/textAppearance*`, shape and
elevation defaults. A **style** (`styles.xml`) is a bundle of attributes applied to **one widget**
via `style="@style/…"` (padding, a text appearance, a button variant). Rule of thumb: theme =
app-wide tokens; style = a widget's look.

## Reference tokens, never hardcode

Read colors and text as **theme attributes** (`?attr/colorPrimary`, `?attr/colorSurface`,
`?attr/textAppearanceBodyLarge`) so a screen recolors correctly under theme overlays and dark mode.
Never a raw `#RRGGBB` in a layout. Retheme a subtree with a `ThemeOverlay.*` applied through
`android:theme` on a container (or `MaterialThemeOverlay`), which remaps just those attributes for
its children.

```xml
<TextView
    style="@style/TextAppearance.App.Headline"
    android:textColor="?attr/colorOnSurface"
    android:background="?attr/colorSurface" />
```

## Material Components, not bare widgets

Use the Material widgets so tokens apply for free: `MaterialButton` (with `?attr/materialButton*`
styles / `app:icon`), `TextInputLayout` + `TextInputEditText` (labels, errors — see
`forms-validation.md`), `MaterialCardView`, `MaterialToolbar`, `Chip`, `BottomNavigationView`. They
read the theme attributes above, so a token change reskins the app.

## Dark mode via resource qualifiers

Provide a `values-night/` variant (colors, and any drawables that differ) and use a **DayNight**
theme; the system swaps at runtime. Let the user override with
`AppCompatDelegate.setDefaultNightMode(...)`. Because widgets read `?attr/colorSurface` etc., dark
mode mostly falls out of the night color set — hardcoded hex is exactly what breaks it.

## Spacing and shape tokens

Centralize spacing in `dimens.xml` (`@dimen/spacing_md`) and reference it in layouts instead of
magic `16dp` literals, so rhythm stays consistent and tunable. Define corner families with
`ShapeAppearance`/`ShapeAppearanceOverlay` and hang them off the theme
(`shapeAppearanceSmallComponent`, …) or a widget's `app:shapeAppearanceOverlay`.

## Reusable primitives as custom Views

When a compound of widgets recurs (a labeled stat, an avatar+name row), extract a custom/compound
`View` — subclass a `ViewGroup`, inflate a layout with ViewBinding, expose typed setters and
`declare-styleable` XML attributes — rather than copy-pasting the same block across layouts. This is
the View-system equivalent of a shared component.

## Anti-patterns

- Hardcoded `#RRGGBB` / raw `dp` literals in layouts instead of `?attr/…`, `@color/…`, `@dimen/…`.
- Cramming widget-specific attributes into the app theme, or defining app-wide tokens as a per-widget style.
- Plain `Button`/`EditText` where a Material widget would inherit the theme; overriding colors per-widget.
- A separate hand-forked dark theme instead of `values-night/` + DayNight (drifts from the light one).
- Copy-pasting the same widget cluster across layouts instead of a custom/compound View.

## Checklist

- [ ] App theme extends `Theme.Material3.*`; tokens are theme attributes, widget looks are styles
- [ ] Colors/text/spacing referenced via `?attr/…`/`@dimen/…` — no hardcoded hex or magic dp
- [ ] Material Components used; dark mode via `values-night/` + DayNight (no forked theme)
- [ ] Recurring widget clusters extracted into custom/compound Views with `declare-styleable` attrs
