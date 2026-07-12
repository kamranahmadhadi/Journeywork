# UI Design System (React Native)

> **React Native supplement** to `skills/ui-design-system/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Tokens & theming

- Define tokens as a typed TS object (`theme.colors.surface`, `theme.spacing.md`, radii,
  typography, motion durations) with a light and a dark variant of the color set.
- Provide via context; resolve the active scheme with `useColorScheme()` (re-renders on system
  theme change). Support a user override (system/light/dark) persisted in settings.
- `PlatformColor()` gives you native adaptive system colors where you want platform-true chrome
  (0.86: `android_ripple` accepts PlatformColor too).

## Styling approach (pick ONE, record it in docs/architecture.md)

- **StyleSheet.create + theme object** — zero dependencies, fully typed, fine for most apps.
- **NativeWind** — Tailwind classes, great DX if the team thinks in Tailwind; tokens live in
  tailwind.config.
- **Tamagui** or **Shopify Restyle** — token-enforced typed styling systems; Tamagui adds a
  compiler + universal (web) story.
  Whatever you pick, confirm current New-Architecture support and don't mix two systems.

## Primitives

- Build `AppText`, `AppButton`, `AppTextField`, `AppCard`, `AppSheet` wrapping RN core components —
  stateless, variants via props mapped to tokens.
- `AppText` is where font family, scaling behavior, and color default live — features never use raw
  `<Text>`; that's how token discipline actually sticks in RN.
- Pressables: use `Pressable` (with `android_ripple`) inside primitives, not `TouchableOpacity`
  scattered through features.

## Assets

- Icons: `@expo/vector-icons` / react-native-vector-icons, or SVG via react-native-svg +
  SVGR-generated components.
- Images: **expo-image** (or a fast-image equivalent) for caching + placeholders; declare explicit
  dimensions to avoid layout shift.

## Anti-patterns

- Inline hex colors / magic padding numbers in feature screens.
- Raw `<Text>`/`<Button>` in features instead of primitives.
- Two styling systems mixed (StyleSheet here, NativeWind there).
