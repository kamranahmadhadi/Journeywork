# Platform Interop (React Native)

> **React Native supplement** to `skills/platform-interop/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native — **New Architecture only; the legacy bridge no longer exists.**
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## When you need native code

Check reactnative.directory for a maintained, New-Architecture-compatible library first. Legacy
bridge (`NativeModules`) libraries **cannot run** on 0.85+ — a library's New-Arch support is a hard
gate, not a preference.

## Writing native modules (in preference order)

- **Expo Modules API** — Swift/Kotlin DSL, the least ceremony, works in bare RN apps too. Default
  choice for app-local native needs.
- **Nitro Modules** — codegen'd, statically-typed, the performance-focused option for hot-path
  native calls.
- **Turbo Native Modules / Fabric Native Components** — RN core's own system: write a typed spec in
  TS, codegen generates the native interfaces; C++/JSI available for shared cross-platform native
  logic. Most control, most boilerplate.

Whichever you pick: keep the JS-facing surface a small typed interface returning plain data, and
wrap it behind your own module in `data/`/`core/` so features don't import the native package
directly.

## Native project configuration

- **Expo**: never hand-edit `ios/`/`android/` — use **config plugins** in `app.config.ts` (the
  prebuild regenerates native projects; manual edits are lost). Permissions with usage strings go
  through the relevant module's plugin options (`NSCameraUsageDescription` etc.).
- **Bare**: edit `AndroidManifest.xml` / `Info.plist` directly; every iOS capability access needs
  its usage-description string or App Store review rejects.
- Runtime permission requests via `react-native-permissions` or the matching expo module — behind
  your shared interface.

## JS-level platform splits

File suffixes (`.ios.tsx`/`.android.tsx`) and `Platform.select` — see architecture-patterns.md.
Keep both implementations conforming to one shared TS interface, and keep feature parity documented.

## Anti-patterns

- Adding a library without checking New-Architecture support (runtime crash, not a warning).
- Hand-editing `ios/`/`android/` in an Expo project (prebuild wipes it).
- Exposing a native module's raw API across the app instead of your typed wrapper.
- Old bridge-era tutorials (`NativeModules.MyModule`, `RCT_EXPORT_METHOD` without codegen specs) —
  the architecture they target is gone.
