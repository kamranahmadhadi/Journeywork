# UI Design System (Material 3 + Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/ui-design-system/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Material 3 as the base (why: it's the design system, not just a widget set)

Use `androidx.compose.material3` — never mix in the old `androidx.compose.material` (M2) in the same tree. The `MaterialTheme` composable exposes three token sets: `MaterialTheme.colorScheme`, `.typography`, `.shapes`. Read tokens from these; never hardcode a hex color or a `dp` font size at a call site.

## Tokens live in `ui/theme/`

Keep `Color.kt`, `Type.kt`, `Shape.kt`, and `Theme.kt` together. Define a full `lightColorScheme()` **and** `darkColorScheme()` — Compose does not derive one from the other. Custom tokens M3 doesn't model (spacing, elevation ramps, brand accents) go through a `CompositionLocal` so they theme uniformly:

```kotlin
data class Spacing(val sm: Dp = 8.dp, val md: Dp = 16.dp, val lg: Dp = 24.dp)
val LocalSpacing = staticCompositionLocalOf { Spacing() }
```

## `AppTheme { }` wrapper owns the wiring

One entry point provides colors + your custom locals in a single place:

```kotlin
@Composable fun AppTheme(dark: Boolean = isSystemInDarkTheme(), content: @Composable () -> Unit) {
    val ctx = LocalContext.current
    val scheme = when {
        Build.VERSION.SDK_INT >= Build.VERSION_CODES.S ->            // dynamic color: Android 12 / API 31+
            if (dark) dynamicDarkColorScheme(ctx) else dynamicLightColorScheme(ctx)
        dark -> DarkColors else -> LightColors                       // static brand fallback
    }
    CompositionLocalProvider(LocalSpacing provides Spacing()) {
        MaterialTheme(colorScheme = scheme, typography = AppType, shapes = AppShapes, content = content)
    }
}
```

Gate dynamic color (Material You) behind a flag if brand fidelity matters — it overrides your brand hues with the wallpaper palette.

## Stateless, token-driven primitives

Wrap M3 components as `AppButton`, `AppTextField`, etc. — stateless, hoisted state, styled only from tokens. This is your one seam for restyling. Never pass a raw `Color`/`Dp` in; read from `MaterialTheme`/`LocalSpacing` inside.

## Previews and layout

Annotate primitives with `@Preview`; drive variants with a `@PreviewParameterProvider`, and add `@Preview(uiMode = UI_MODE_NIGHT_YES)` for dark. Draw edge-to-edge with `enableEdgeToEdge()` in the Activity, structure screens with `Scaffold` (it supplies `innerPadding`), and apply `Modifier.windowInsetsPadding`/`.safeDrawingPadding` — don't hardcode status/nav bar heights.

## Anti-patterns

- Mixing `material` (M2) and `material3` composables — mismatched theming and ripples.
- Hardcoding hex colors or `dp` type sizes at call sites instead of reading tokens.
- Shipping dynamic color with no static fallback, or below API 31 (crashes/blank palette).
- Defining only a light `ColorScheme`; dark mode then renders unreadable.
- Ignoring `Scaffold` `innerPadding`, so content draws under the system bars.

## Checklist

- [ ] `AppTheme { }` provides `colorScheme` (light+dark), typography, shapes, and custom locals
- [ ] Dynamic color gated to API 31+ with a static brand fallback
- [ ] Reusable primitives are stateless and read only from tokens/`CompositionLocal`
- [ ] Screens are edge-to-edge via `Scaffold` + insets; `@Preview` covers light and dark
