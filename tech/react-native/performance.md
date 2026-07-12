# Performance (React Native)

> **React Native supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native, Hermes V1.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Measure first — with the right build

- **React Native DevTools** (0.86 line has meaningful improvements): React Profiler for re-render
  counts and commit timing; the perf monitor overlay for JS/UI FPS.
- JS-thread FPS lies in dev builds — measure real performance on a **release build** on a real
  (mid-range Android) device. `react-native-release-profiler` / Flashlight for release-mode traces;
  Android Studio profiler and Xcode Instruments for native CPU/memory.
- Hermes V1 (default since 0.84) improved startup/throughput — re-measure old assumptions after
  upgrading rather than porting old workarounds.

## Common fixes

- **Lists**: **FlashList** (or FlatList) with stable `keyExtractor`; memoized item components with
  primitive/stable props; no inline closures creating new props per row per render. List perf is
  ~90% of RN "my app is slow" reports.
- **Re-renders**: narrow store selectors (see state-management.md); split contexts that change at
  different rates; `React.memo` on expensive leaves. React 19 reduces manual memo pressure — still
  verify with the Profiler, don't assume.
- **JS thread**: keep it free — gesture/animation work on the UI thread via Reanimated worklets;
  chunk heavy computation or move it server-side; avoid synchronous multi-MB MMKV/JSON parses on
  the render path.
- **Startup**: keep the entry module light (deep import trees execute at launch); lazy-load heavy
  screens; `expo-image`/fast image caching with explicit dimensions.
- **Size**: Android App Bundle + R8 (default); audit JS bundle with `npx react-native-bundle-visualizer`
  (moment-style locale bloat is still the classic offender).

## Anti-patterns

- Profiling in `__DEV__` and optimizing ghosts.
- Anonymous `renderItem` closures + unkeyed lists.
- `console.log` left in hot paths of release builds (it costs — strip via babel; see code-quality.md).
- Blaming RN for a 3,000-node screen no platform renders fast.
