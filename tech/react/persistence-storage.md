# Persistence & Storage (React, web)

> **React (web) supplement** to `skills/persistence-storage/SKILL.md`. Read the generic skill
> first. Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Choose the right store

- **`localStorage`** — small non-sensitive KV (theme, dismissed banners, draft flags). Synchronous
  (don't hammer it in render paths), ~5MB, string-only — JSON with a zod parse on read.
- **`sessionStorage`** — same but per-tab, gone on close (multi-step flow scratch state).
- **IndexedDB** — structured/large/queryable client data (offline caches, drafts, files). Use the
  **`idb`** wrapper (or Dexie) — the raw API is miserable. TanStack Query's persister can sit on it.
- **Cookies** — only for what the *server* needs on every request (session — httpOnly, set by the
  server; see authentication.md). Not a client KV store.
- **Origin Private File System / Cache Storage** — big binaries and offline assets (with a service
  worker — see platform-interop.md).

## Rules

- **Nothing sensitive client-side**: all browser storage is readable by any JS on the origin (XSS)
  and by the user. Tokens/PII stay server-side behind httpOnly cookies.
- Version every persisted shape: `{ version: 2, data: … }` + a migrate step on read (Zustand
  persist has it built in). Users return after months — assume every stored shape is stale.
- zod-parse everything read from storage — treat it as untrusted input (users and extensions edit
  it); a `safeParse` failure falls back to defaults, never crashes.
- Storage can be unavailable (private mode quirks, quota, disabled cookies) — wrap access in a
  try/catch adapter with an in-memory fallback.
- Multi-tab: `storage` events (localStorage) or `BroadcastChannel` if tabs must stay in sync.

## Anti-patterns

- Tokens or PII in localStorage/IndexedDB.
- `JSON.parse(localStorage.getItem(k)!)` — unvalidated, unversioned, crash-on-legacy.
- Using localStorage as a poor man's database (that's IndexedDB's job).
