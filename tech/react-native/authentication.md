# Authentication (React Native)

> **React Native supplement** to `skills/authentication/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Token storage

- **expo-secure-store** (Expo) or **react-native-keychain** (bare) — Keychain on iOS,
  Keystore-encrypted storage on Android. Confirm New-Architecture support for the exact version.
- Never AsyncStorage, MMKV without encryption keys, or redux-persist for tokens. MMKV *with* an
  encryption key still stores that key somewhere — secure storage is the only correct home.
- Wrap in a small `TokenStore` interface so the rest of the app doesn't know the library.

## OAuth / OIDC

- **react-native-app-auth** (AppAuth wrapper, bare) or **expo-auth-session** (Expo) — both do
  Authorization Code + **PKCE** correctly. Never the implicit flow, never a WebView login (blocked
  by Google, phishable) — these libraries use the system browser/custom tabs.
- Register the redirect scheme in app config; validate `state` (the libraries do — don't bypass).
- Apple sign-in: required by App Store review if you offer any third-party login on iOS —
  `expo-apple-authentication` / `@invertase/react-native-apple-authentication`.

## Session lifecycle

- 401 → single-flight refresh in the API client (see networking-api.md); on refresh failure clear
  secure storage and flip the auth-gated navigator (see navigation.md) — one place, not per screen.
- Auth state itself (signed-in boolean, user profile) lives in a store; **tokens do not** — the
  client reads them from secure storage.

## Biometrics

`expo-local-authentication` / `react-native-biometrics` to gate access to the stored session
(Face ID/Touch ID/BiometricPrompt). Always offer the non-biometric fallback; add
`NSFaceIDUsageDescription` on iOS.

## Anti-patterns

- Tokens in AsyncStorage/plain MMKV (readable on a rooted/jailbroken device or from backups).
- WebView-embedded login pages.
- Deciding "signed in" from the presence of a possibly-expired token instead of validating/refreshing.
