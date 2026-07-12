---
name: persistence-storage
description: Local/on-device storage for any app — choosing between key-value storage, a database, files, and secure storage. Use when persisting data, caching, or storing tokens/secrets. Consult before writing anything to disk.
---

# Persistence & Storage

## Choose the right store (why: correctness + security)

- **Key-value / preferences** — app state, flags, small caches. The platform's standard KV mechanism.
  Default for non-secret small data.
- **Database** — relational/large/queryable datasets, via the ecosystem's standard embedded database
  with typed access.
- **Files/blob storage** — large binaries (media, exports).
- **Secure storage** — secrets ONLY: auth/refresh tokens, PII. The platform's encrypted credential
  store (Keychain, Keystore, OS keyring, httpOnly cookies on web). Hardware-backed where available.

## Rules

- Tokens/PII → secure storage. Never key-value storage or the database for secrets.
- Version persisted shapes; provide migrations (database migration files; a schema `version` field
  for KV blobs). Unversioned persisted state crashes on app update.
- Wrap storage behind a small interface in the domain/data layer so call sites depend on your
  abstraction, not the library.
- Reads/writes off the UI thread; serialize stored values with the stack's standard serializer.

## Anti-patterns

- Storing JWTs/tokens in plain key-value storage or the database.
- Calling the storage library directly all over the codebase.
- Unversioned persisted state that crashes on app update.

## Checklist

- [ ] Secrets in secure storage only
- [ ] Right store per data shape (KV vs database vs files)
- [ ] Persisted shapes versioned + migratable
- [ ] Access wrapped behind an interface

## Stack-specific notes

Everything above applies to any stack. Before persisting, check
`tech/<stack>/persistence-storage.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/persistence-storage.md`) and read it if it exists — it holds the stack's
concrete storage libraries. Add new stack-specific lessons there, not here.
