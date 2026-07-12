# Persistence & Storage (React Native)

> **React Native supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill
> first. Baseline: current stable React Native, New Architecture.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Choose the right store

- **Key-value: react-native-mmkv** — synchronous, ~30x faster than AsyncStorage, the default for
  app state/flags/small caches (use the New-Architecture/Nitro-based major for RN 0.85+).
  AsyncStorage survives only as a compatibility dependency of older libraries.
- **Database**: **expo-sqlite** (Expo, includes migrations + Drizzle/knex-style usage) or
  **OP-SQLite** (bare, fastest) for relational data; **WatermelonDB** when you need a
  sync-engine-shaped offline database. Pair SQLite with **Drizzle ORM** for typed queries.
- **Files/blobs**: `expo-file-system` / `react-native-fs` (media, exports, downloads).
- **Secure storage**: secrets only — see authentication.md.

## Rules

- Version every persisted shape: SQL migration files for the database; a `version` field +
  migrate step for KV-persisted JSON (Zustand persist has this built in — use it).
- Wrap storage behind an interface in `data/` — call sites depend on `SettingsStore`, not on MMKV.
- MMKV is synchronous — fine for small values, but don't park multi-MB JSON blobs in it on the
  render path; that work belongs in SQLite or files.
- Serialize deliberately (zod-validated JSON) so a corrupt/stale value fails safe, not with a
  runtime type error three screens later.

## Gotchas

- iOS backups: Keychain and files persist differently across reinstall/restore — don't assume a
  fresh install has empty secure storage (Keychain survives app deletion on iOS).
- Android `allowBackup` copies app data to device backups — decide explicitly; disable for
  sensitive data.

## Anti-patterns

- Tokens/PII in MMKV/AsyncStorage/SQLite.
- AsyncStorage for new code (slow, async ceremony for no benefit).
- Unversioned persisted JSON that crashes after a model change ships.
