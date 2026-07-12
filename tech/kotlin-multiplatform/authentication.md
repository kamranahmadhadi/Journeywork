
# Authentication

> **Kotlin Multiplatform (Compose) supplement** to `skills/authentication/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Token lifecycle (why: security + reliability)

- Store access + refresh tokens in **secure storage** (`expect`/`actual` — Keychain/Keystore), never plain settings.
- Attach the access token via the Ktor `Auth` (bearer) plugin's `loadTokens`.
- On 401, the `Auth` plugin's `refreshTokens` refreshes **once** and replays — it is single-flight by design; keep it that way.
- On refresh failure, clear the session and switch the nav graph to the auth flow (at the `NavHost` level).

## OAuth / OIDC

Use a PKCE flow via a platform AppAuth integration behind `expect`/`actual` (or a KMP OAuth library).
Validate `state`/`nonce`. Handle the redirect via configured deep links (validate args).

## Biometrics

Gate access to the stored session with biometrics via `expect`/`actual` — `BiometricPrompt` (Android) /
`LocalAuthentication` (iOS). Always provide a non-biometric fallback.

## Anti-patterns

- Tokens in settings/DataStore/SQLDelight or in `UiState`/a holder.
- Hand-rolling refresh (concurrent refreshes / thundering herd) instead of the `Auth` plugin.
- Trusting deep-link params without validation.

## Checklist

- [ ] Tokens in secure storage (expect/actual)
- [ ] Single-flight refresh via Ktor `Auth`
- [ ] PKCE + state/nonce validated
- [ ] Biometric gate with fallback
