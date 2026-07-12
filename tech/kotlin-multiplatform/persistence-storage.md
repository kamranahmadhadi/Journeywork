
# Persistence & Storage

> **Kotlin Multiplatform (Compose) supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Choose the right store (why: correctness + security)

- **multiplatform-settings** (or **AndroidX DataStore** multiplatform) — KV for app state, flags, small caches. Default for non-secret KV.
- **SQLDelight** — relational/large/queryable datasets. Typesafe SQL generating a common Kotlin API; backed by the native driver per platform.
- **Secure storage** via `expect`/`actual` — secrets ONLY: auth/refresh tokens, PII. Keychain on iOS, EncryptedSharedPreferences/Keystore on Android. Hardware-backed where available.

## Rules

- Tokens/PII → secure storage. Never settings/DataStore/SQLDelight for secrets.
- Version persisted shapes; provide migrations (SQLDelight `.sq` migrations; a schema `version` for settings).
- Wrap storage behind a `domain`/`data` interface so call sites depend on your abstraction, not the library.
- Reads/writes off the main dispatcher; serialize stored values with kotlinx.serialization.

## Anti-patterns

- Storing JWTs/tokens in settings/DataStore/SQLDelight.
- Calling the storage library directly all over the codebase.
- Unversioned persisted state that crashes on app update.

## Checklist

- [ ] Secrets in secure storage only (expect/actual)
- [ ] Right tool per data type (KV vs SQLDelight)
- [ ] Persisted shapes versioned + migratable
- [ ] Access wrapped behind an interface
