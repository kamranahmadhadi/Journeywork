# Security (React Native)

> **React Native supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The RN-specific truth: the JS bundle is readable

Anything in JS ships in the app package. Hermes bytecode is **not encryption** — strings (API keys,
endpoints) are extractable with basic tooling. Consequences:

- API keys/secrets never go in JS, `EXPO_PUBLIC_*` env vars, or app config `extra` — those are all
  bundled. A key the client must use directly (maps SDKs etc.) should be scoped/restricted
  server-side (referrer/bundle-id restrictions, quotas); real secrets live only on your backend.
- Sensitive logic (pricing, entitlements, anti-cheat) is server-side; the client renders results.

## Core controls

- **Tokens** → Keychain/Keystore via expo-secure-store / react-native-keychain (see
  authentication.md).
- **Transport**: HTTPS only (Android blocks cleartext in release by default — don't ship an
  exception). Certificate pinning for high-value APIs via native config (OkHttp pinning /
  TrustKit / an Expo config plugin) — with a rotation plan, since a bad pin bricks the app.
- **Input**: zod-parse every deep link, push payload, and socket event before use.
- **Logging**: strip `console.*` from release via `babel-plugin-transform-remove-console`; never
  log tokens/PII.
- **Release hardening**: R8 enabled for Android (default); `__DEV__`-gated debug tooling only;
  verify no dev-server/debug endpoints in the shipped config.
- **Screens with sensitive data**: consider `expo-screen-capture`/FLAG_SECURE (Android) to block
  screenshots/recents-preview where it matters (banking, health).

## Pre-release pass

OWASP **MASVS** basics: storage, network, platform interaction (deep links/intents), code quality,
resilience. Plus RN-specific: grep the built bundle for known secret patterns before shipping
(`strings` on the artifact is what an attacker runs first).

## Anti-patterns

- "It's fine, it's in an env var" (bundled) or "Hermes bytecode hides it" (it doesn't).
- OTA updates configured without signing/channel discipline (an OTA channel is remote code
  execution by design — protect it like a deploy pipeline; see ci-cd-release.md).
- Trusting client-side entitlement checks alone.
