
# Security

> **Kotlin Multiplatform (Compose) supplement** to `skills/security/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Core controls (why: protect users + pass review)

- **Secrets**: never in source, logs, or snapshots, and never bundled into the APK / iOS framework. App config via BuildKonfig (non-secret); user secrets/tokens in secure storage (`expect`/`actual`).
- **Transport**: HTTPS only; consider certificate pinning for high-value APIs (Ktor engine / OkHttp pinner).
- **Storage**: encrypt sensitive local data; tokens in secure storage only (Keychain/Keystore).
- **Input**: treat deep links, push payloads, and socket events as untrusted — parse with kotlinx.serialization and validate before use.
- **Logging**: redact tokens/PII; strip verbose logs in release (R8/ProGuard `assumenosideeffects` for log calls).
- **Android release**: R8/ProGuard enabled (shrink + obfuscate). **iOS**: no secrets readable in the `Shared` framework binary.

## Pre-release MASVS-basics pass

Storage, crypto/keys, network, platform interaction (deep links, IPC), code quality (no debug flags),
resilience (no secrets in the binary). Report findings by severity; block on highs.

## Anti-patterns

- API keys hardcoded in Kotlin (extractable from the APK/framework).
- Logging full requests/responses in production.
- Trusting deep-link/notification/socket payloads without parsing + validation.

## Checklist

- [ ] No secrets in binary/logs
- [ ] Tokens in secure storage, HTTPS enforced
- [ ] External input parsed + validated
- [ ] MASVS-basics pass before ship; R8 on for Android release
