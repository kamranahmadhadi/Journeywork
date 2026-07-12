# React Native — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete React Native guidance (Android + iOS) supplementing the generic skills in `skills/`.
Each file matches the skill of the same area; read the generic SKILL.md first.

**Baseline: current stable React Native** (verify at setup). *Example, as of July 2026
(illustrative, not a pin): React Native 0.86.* What that implies everywhere in these files:
**New Architecture only** (the legacy bridge was removed in 0.84–0.85 — every native library must
support it), **Hermes V1** default engine with full `Intl`, React 19.2.x, Node 22 LTS, precompiled
iOS binaries, and the repo under the `react` GitHub org. 0.86 itself shipped no breaking changes;
0.83.x and older are unsupported.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | Expo vs bare init + detection markers, New-Arch/Hermes baseline, align-deps, env config |
| architecture-patterns.md | architecture-patterns | src/ feature-first layout, Expo Router thin routes, platform file suffixes |
| navigation.md | navigation | Expo Router typed routes / React Navigation static API, deep-link validation |
| state-management.md | state-management | TanStack Query vs Zustand split, selectors, MMKV persist + migrations |
| data-fetching.md | data-fetching | TanStack Query v5 + NetInfo/AppState wiring, offline mutation queue |
| networking-api.md | networking-api | one client, zod at the boundary, single-flight refresh, emulator/cleartext gotchas |
| authentication.md | authentication | expo-secure-store/react-native-keychain, AppAuth PKCE, biometric gate |
| persistence-storage.md | persistence-storage | MMKV over AsyncStorage, expo-sqlite/OP-SQLite + Drizzle, versioned shapes |
| forms-validation.md | forms-validation | react-hook-form + zod Controller pattern, keyboard-controller |
| ui-design-system.md | ui-design-system | typed token theme, useColorScheme, one styling system, AppText discipline |
| accessibility.md | accessibility | accessibilityRole/Label/State, font scaling, RNTL role queries |
| animations-gestures.md | animations-gestures | Reanimated 4 worklets (New-Arch only), gesture-handler 2, memory note |
| testing.md | testing | Jest + RNTL + userEvent, official native-module mocks, Maestro/Detox |
| performance.md | performance | release-build profiling, FlashList, JS-thread hygiene, bundle audit |
| security.md | security | the JS bundle is readable — no secrets in JS; pinning, OTA channel = deploy infra |
| ci-cd-release.md | ci-cd-release | EAS Build/Submit/Update or Fastlane; CodePush is dead; runtimeVersion rules |
| internationalization.md | internationalization | i18next + Hermes Intl (no polyfills), I18nManager RTL restart gotcha |
| push-notifications.md | push-notifications | expo-notifications / RNFirebase+Notifee, Android 13 permission, cold-start tap |
| platform-interop.md | platform-interop | Expo Modules API / Nitro / Turbo Modules, config plugins, New-Arch gate |
| realtime-sockets.md | realtime-sockets | iOS background socket death, NetInfo reconnect + snapshot resync |
| legacy-onboarding.md | legacy-onboarding | the 0.85 bridge-removal cliff, upgrade sequencing, align-deps |
| code-quality.md | code-quality | tsc in the check loop, hooks lint discipline, console strip |
