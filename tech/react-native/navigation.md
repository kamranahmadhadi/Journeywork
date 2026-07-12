# Navigation (React Native)

> **React Native supplement** to `skills/navigation/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Expo projects: Expo Router** — file-based routing over React Navigation, with generated
  **typed routes** (`experiments.typedRoutes` / default in recent SDKs). Routes are files;
  `useLocalSearchParams` reads params.
- **Bare projects: React Navigation** (v7+ line — check its compatibility table against your exact
  RN minor). Prefer the **static API** (`createStaticNavigation`) — it gives typed routes and
  automatic deep-link path generation with less boilerplate than the dynamic API.
- Native stacks (`@react-navigation/native-stack` / Expo Router default) over JS stacks — real
  platform transitions and better performance.

## Type-safe routes

- React Navigation: declare one `ParamList` type per navigator; never `as never` casts to silence
  navigation types — that's the stringly-typed smell.
- Params are IDs and small serializable values only. Non-serializable params break state
  persistence and deep linking, and React Navigation warns loudly.

## Patterns

- **Auth gating**: conditionally render stacks at the navigator level (`SignedIn`/`SignedOut`
  groups — static API `if` config, or Expo Router protected routes/`Redirect` in a group layout).
  Don't guard inside screens.
- **Deep linking**: set the `scheme` in app config; add iOS Universal Links (associated domains) and
  Android App Links (intent filters + assetlinks.json) for https links. React Navigation's
  `linking` config (or Expo Router's file paths) maps URL → screen. **Validate every param with
  zod on arrival** — deep links are untrusted input.
- **Tabs**: independent stacks per tab; share state via stores, not params.

## Gotchas

- A cold-start deep link is easy to drop: with React Navigation use the `linking` prop (it handles
  `getInitialURL`); if you hand-roll, you must check `Linking.getInitialURL()` yourself.
- Keep navigation out of stores — navigate from components/effects via the hook, or a typed
  `navigationRef` for edge cases (foreground push taps).
