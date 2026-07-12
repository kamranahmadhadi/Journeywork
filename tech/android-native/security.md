# Android Security (Kotlin + Jetpack Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/security/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Shrink & obfuscate release builds (why: raises the bar for static analysis)

Turn on R8 for `release`: `minifyEnabled true` + `shrinkResources true`. R8 is the default
shrinker/optimizer/obfuscator — no separate ProGuard. Keep rules in `proguard-rules.pro`; add
`-keep` only for what reflection/serialization touches (Gson/Moshi models, `@Keep` classes, JNI).
Ship the treated code and **upload the `mapping.txt`** (see `ci-cd-release.md`) so crashes deobfuscate.
Obfuscation is not a security control on its own — it does not protect secrets baked into the binary.

## Network Security Config (why: HTTPS-only, opt-in pinning)

Point the manifest at `res/xml/network_security_config.xml` via `android:networkSecurityConfig`.
Set `cleartextTrafficPermitted="false"` for a real domain allowlist; never ship debug cleartext to prod.

```xml
<domain-config cleartextTrafficPermitted="false">
    <domain includeSubdomains="true">api.example.com</domain>
</domain-config>
```

Certificate pinning (`<pin-set>`) is optional and **only with a rotation plan** — pin a backup key
and set an `expiration`, or a server cert rotation bricks installed apps. Prefer pinning the CA/intermediate.

## Secrets at rest & in transit

- Persist tokens/keys with **EncryptedSharedPreferences** (or DataStore + a **Keystore**-wrapped key).
  Keys live in the AndroidKeyStore (hardware-backed / StrongBox where available), never in app storage.
- **No secrets in code, `BuildConfig`, the manifest, `strings.xml`, or any resource** — all ship in the
  APK/AAB and are trivially extracted. Keep real secrets server-side; mint short-lived tokens.
- Prefer **BiometricPrompt**-gated Keystore keys (`setUserAuthenticationRequired`) for sensitive material.

## Attack surface & attestation

- Set **`android:exported`** explicitly on every `activity`/`service`/`receiver`/`provider` (required
  since Android 12/API 31). Default to `false`; export only what genuinely needs cross-app access.
- Treat **deep-link and intent extras as untrusted** — validate/whitelist hosts, paths, and IDs; never
  route them straight into WebViews, SQL, or file paths. Verify app links with `autoVerify`.
- Use the **Play Integrity API** for device/app attestation (nonce verified server-side) — not client-side
  root checks, which are bypassable. Measure against **OWASP MASVS/MASTG** as the security bar.

## Anti-patterns

- Leaving `minifyEnabled false` on release, or `-keep class ** { *; }` blanket keeps that defeat R8.
- Certificate pinning with no backup pin or expiry — an outage waiting to happen.
- API keys / signing material in `BuildConfig`, `local.properties` committed, or `strings.xml`.
- `android:exported="true"` (or unset on a component with an intent filter) without a reason.
- Logging tokens, auth headers, or PII — strip them from `Log`/crash breadcrumbs in release.

## Checklist

- [ ] Release build runs R8 (`minifyEnabled` + `shrinkResources`) with minimal keep rules
- [ ] Network Security Config forbids cleartext; any pinning has a rotation/backup plan
- [ ] Secrets stored via EncryptedSharedPreferences/Keystore — none in code, `BuildConfig`, or resources
- [ ] Every component sets `android:exported`; deep-link/intent input validated; Play Integrity for attestation
