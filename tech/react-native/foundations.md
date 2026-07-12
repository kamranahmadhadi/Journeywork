# Project Foundations (React Native)

> **React Native supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill
> first; this file holds the RN-specific stack choices, APIs, and gotchas.
> **Baseline: current stable React Native** — New Architecture only, Hermes V1, paired with the matching React (currently React 19.2.x).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## What the current baseline means

- **New Architecture is the only architecture.** The legacy bridge was physically removed in
  0.84–0.85 — there is no interop layer or fallback. Every native library must declare New
  Architecture support or it will not run. Check libraries on reactnative.directory before adding.
- **Hermes V1** is the default JS engine (since 0.84); JSC is gone from core. Hermes ships full
  `Intl` — no date/number polyfills needed.
- **Precompiled iOS binaries** ship by default (since 0.84) — much faster iOS builds; don't fight
  it by building core from source unless you patch RN internals.
- **React 19.2.x** is the paired React version; **Node 22 LTS** (≥22.11) is required.
- 0.86 itself has **no breaking changes** (second such release in a row); releases older than three
  minors (0.83.x and below) are unsupported. The repo now lives under the `react` GitHub org
  (React Foundation) — old `facebook/react-native` links redirect.

## Initialize

- **Default: Expo** — `npx create-expo-app@latest`. Expo is the recommended framework; you get
  config plugins, EAS, and typed router. **Pairing gotcha:** each Expo SDK pins one RN minor
  (SDK 56 → RN 0.85). If you need RN 0.86 on day one, use the bare/community path or wait for the
  next SDK; otherwise adopt the SDK's pinned minor.
- **Bare**: `npx @react-native-community/cli@latest init MyApp` (installs the current stable RN).
- TypeScript is the default — keep `strict: true` from day one.
- Use a **dev client** (or bare debug build) for anything with custom native modules; Expo Go only
  supports the modules bundled with its SDK.

## Expo or bare? Detect it, don't guess

When CLAUDE.md doesn't say (unfamiliar repo, `/audit-app`), read the markers — the answer flips
several rules in this folder (native config ownership, release lanes, library picks):

- **Expo**: `expo` in `package.json` dependencies, plus `app.json`/`app.config.ts` with an `expo`
  key. `eas.json` → EAS build/submit/update pipelines. `expo-dev-client` present → custom native
  code via dev builds.
- **Bare**: committed, hand-maintained `ios/` + `android/` with no `expo` package;
  `react-native.config.js` and Fastlane files are the usual companions.
- **The trap**: an Expo project after `npx expo prebuild` has `ios/`/`android/` folders too. If the
  `expo` package and config plugins are present, treat the native folders as **generated** — config
  changes go through `app.config.ts` plugins, not manual edits (see platform-interop.md). Check
  whether the native folders are gitignored (continuous native generation — plugins are the source
  of truth) or committed and manually drifted (an audit finding: decide which source of truth wins
  before any native change).

Record the verdict in CLAUDE.md so no future session re-derives it.

## Version management

- One manifest: `package.json` + lockfile. Enforce ecosystem alignment with
  `@rnx-kit/align-deps` — RN, React, Metro, Reanimated, gesture-handler, and navigation move as a
  compatible set (this is RN's compatibility matrix).
- Upgrades: `npx expo install --fix` (Expo) or the **Upgrade Helper**
  (react-native-community.github.io/upgrade-helper) diff for bare projects. One minor at a time.

## Environment & config

- Expo: `app.config.ts` + `EXPO_PUBLIC_*` env vars — these are **public** (bundled into JS);
  bare: `react-native-config`. Either way the JS bundle is extractable from the app — real secrets
  never go in env/config; they live in secure storage or on the server (see security.md).
- Commit `.env.example` with placeholders.

## Checklist

- [ ] Every native dependency confirmed New-Architecture compatible
- [ ] Node 22 LTS; RN/React/ecosystem versions aligned (align-deps clean)
- [ ] TS strict on; dev client set up if custom native code exists
- [ ] No secrets in env/app config; `.env.example` committed
