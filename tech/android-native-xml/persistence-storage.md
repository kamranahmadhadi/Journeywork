# Persistence & Storage

> **Android-native (Kotlin + XML/Views) supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pick the store by shape of the data

- **Room** — relational or queryable data, anything with more than a handful of records, or that you observe. DAOs expose `suspend` writes and **`Flow<T>`** reads (emit on change). Supports migrations and type-safe queries. This is your local source of truth for domain data.
- **DataStore Preferences** — the **replacement for `SharedPreferences`**: small typed key/value settings/flags, read as a `Flow`, written in a transaction. No schema.
- **DataStore Proto** — the same, but with a **typed schema** (a protobuf message) when the KV set grows structure and you want compile-time types and defaults.
- **EncryptedSharedPreferences / Keystore** — secrets at rest (tokens, keys). Never a substitute for the above; see `authentication.md`.

Rule of thumb: queryable/relational → Room; a bag of settings → DataStore; a secret → encrypted store.

## Room migrations (why: a schema bump crashes users otherwise)

Bump `version` and supply a `Migration(from, to)` with the SQL for every shipped schema change.
Set **`exportSchema = true`** and commit the generated JSON under `schemas/` — it's the record
Room's migration tests diff against, and enables auto-migrations.

```kotlin
@Database(entities = [UserEntity::class], version = 2, exportSchema = true)
abstract class AppDb : RoomDatabase()

val MIGRATION_1_2 = object : Migration(1, 2) {
    override fun migrate(db: SupportSQLiteDatabase) =
        db.execSQL("ALTER TABLE user ADD COLUMN avatar_url TEXT")
}
```

**`fallbackToDestructiveMigration()` is dev-only** — it wipes the database on version mismatch;
never ship it on a table holding user data. Test migrations with `MigrationTestHelper`.

## Threading & secrets

- Room `suspend`/`Flow` DAOs already dispatch off the main thread; **never** call `allowMainThreadQueries()`. DataStore is coroutine-first — read/collect on a background dispatcher, keep writes off the UI path.
- Collect DAO `Flow`s in a `ViewModel` (expose as `StateFlow`) and observe them in the Fragment via `repeatOnLifecycle`; never fire a DB call straight from a click listener on the main thread.
- **Never store tokens or PII in plain `SharedPreferences` or an unencrypted Room table.** Encrypt at rest with a Keystore-backed key, or hold secrets only server-side. SQLCipher if the whole DB must be encrypted.

## Anti-patterns

- New KV needs going to `SharedPreferences` instead of DataStore (legacy; blocking, no Flow).
- Shipping without a `Migration` (or with `fallbackToDestructiveMigration`) — silent data loss on update.
- `exportSchema = false`, then no way to write/verify a migration later.
- Blocking the main thread for I/O, or exposing suspend DB calls straight into a Fragment instead of a ViewModel.

## Checklist

- [ ] Store chosen per data shape: Room (queryable) / DataStore (settings) / encrypted (secrets)
- [ ] Room DAOs return `Flow`/`suspend`; migrations written, `exportSchema=true`, schema committed
- [ ] `fallbackToDestructiveMigration` absent from release; migrations tested
- [ ] No tokens/PII in plain SharedPreferences or unencrypted Room; all I/O off the main thread
