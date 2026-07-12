# CI/CD & Release (React Native)

> **React Native supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pipeline shape

- **Expo path (default)**: **EAS Build** (cloud builds, signing managed), **EAS Submit**
  (TestFlight/Play), **EAS Update** (OTA for JS/asset changes). Channels: `development` /
  `preview` / `production` mapped to build profiles in `eas.json`.
- **Bare path**: **Fastlane** — Android `gradle(task: 'bundleRelease')` + `supply`; iOS `match`
  (signing) + `gym` + `pilot`/`deliver` — with keystores/certs in CI secrets.
- **On PR**: `tsc --noEmit`, ESLint, Jest, and at minimum an Android release-mode assemble (it
  catches native/config breakage that Jest can't). Precompiled iOS binaries (RN 0.84+) keep iOS CI
  times reasonable.

## OTA updates — the rules

- **App Center / CodePush is retired (March 2025)** — don't follow old tutorials to it. Use EAS
  Update or a self-hosted expo-updates server.
- OTA covers **JS + assets only**. Any native change (new library with native code, config plugin
  change, RN upgrade) requires a store release — track a `runtimeVersion` so an update never lands
  on an incompatible binary.
- Treat the OTA channel as production deploy infrastructure: signed updates, restricted publish
  rights, staged rollout, and a tested rollback story.
- Stay inside store policy: OTA must not change the app's purpose (both stores allow JS bug-fix
  updates; review-dodging feature swaps are what gets apps pulled).

## Versioning

- One source of truth (app config / package.json) driving `version`, iOS `buildNumber`
  (`CFBundleVersion`), and Android `versionCode` — EAS `autoIncrement` or a Fastlane bump lane.
  Store rejections from stale build numbers are pure waste.

## Anti-patterns

- Local "works on my machine" release builds with no reproducible lane.
- Keystores/provisioning committed to the repo.
- Shipping a native dependency change via OTA (crash on launch for every updated user).
- No staged rollout on Play (100% rollouts turn a bad release into an incident).
