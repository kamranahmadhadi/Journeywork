# Legacy Onboarding & Upgrades (React Native)

> **React Native supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The compatibility matrix (what moves together)

RN ↔ React ↔ Metro (managed by RN) ↔ Reanimated ↔ gesture-handler ↔ React Navigation ↔ every
native library — and on Expo, the **Expo SDK pins the RN minor** (e.g. SDK 56 → RN 0.85), so the
SDK is your upgrade unit. Enforce alignment with `@rnx-kit/align-deps`; check each library's
declared RN range before bumping.

## Audit points specific to RN

- RN version and architecture status: **0.85+ has no bridge** — inventory every native dependency's
  New-Architecture support (reactnative.directory) before planning anything. A legacy-bridge
  library is a hard blocker: replace, patch, or drop it.
- Engine: Hermes assumed from 0.84 (V1 default); any JSC remnants (`jsc-android`, engine config)
  are migration work — JSC left core in the 0.7x/0.8x line.
- Expo or bare? Ejected-then-drifted projects (stale `ios/`/`android/` with manual edits) are the
  riskiest — consider adopting Expo prebuild/config plugins to make native config declarative again.
- OTA setup: **CodePush/App Center retired March 2025** — a codebase still wired to it has a dead
  update path; migrate to EAS Update or self-hosted expo-updates.
- Node version (0.84+ needs 22.x), Xcode/AGP versions against the RN template's.

## Upgrade sequencing

1. Green builds + smoke test on both platforms first (generic skill rule).
2. **Get New-Architecture-clean before crossing 0.85.** On an older app: enable New Arch on your
   current minor, fix/replace incompatible libraries there, *then* walk minors. Crossing the 0.85
   bridge-removal cliff with unaudited libraries is the failure mode.
3. Walk one minor at a time using the **Upgrade Helper** diff (bare) or one Expo SDK at a time
   (`npx expo install --fix`, then the SDK's release notes). Build + run both platforms per step.
4. From 0.83 onward the core team has been shipping little-to-no breaking changes (0.86: none) —
   the pain concentrates in the native-library ecosystem, not RN core. Budget accordingly.

## Anti-patterns

- Jumping multiple minors in one PR ("it's just package.json") — native template changes accumulate.
- Upgrading RN before auditing native libraries for New-Arch support.
- Following pre-2025 upgrade blog posts (bridge/CodePush/JSC advice is now actively wrong).
