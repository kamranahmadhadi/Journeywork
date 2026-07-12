---
name: data-fetching
description: Server-state, caching, and offline behavior for any app — the data layer owning fetching/caching/invalidation, optimistic updates, pagination, and offline-first patterns. Use whenever a screen reads or writes remote data.
---

# Data Fetching (Server State)

## Core idea

**Server state is owned by the data layer**, never by UI state. Either a repository you write or the
ecosystem's query-cache library (e.g. TanStack Query/SWR on web, Store5 on Kotlin) owns fetching,
caching, invalidation, and retries. State holders call the data layer and expose results as UI
state; components subscribe.

## Standards

- One repository/service per domain; it is the only thing that calls the network client (see
  networking-api).
- Expose reads as observable streams so the UI updates reactively; writes as async calls returning a
  typed result/error.
- Cache deliberately: in-memory first, persistent (database) where cold-start data matters.
  Mutations update or invalidate the affected cached streams.
- Use optimistic updates with rollback on failure where the UX warrants it.
- Paginate long lists; keep page params typed.
- Run I/O off the UI thread via injected scheduling; never block the main thread.

## Offline-first (when the product needs it)

- Observe connectivity and pause/resume or fall back to cache.
- Persist the cache for instant cold-start data where appropriate.
- Queue writes while offline; flush on reconnect (idempotently).

## States

Every consuming screen handles loading, error, and empty explicitly — never assume data exists.

## Anti-patterns

- Calling the network client directly from a state holder or component instead of through the data layer.
- Parking server data permanently in UI state instead of letting the data layer own/refresh it.
- Retrying non-idempotent or 4xx requests.

## Checklist

- [ ] Data layer owns server state; UI subscribes
- [ ] Reads reactive, writes return a typed result; invalidation handled
- [ ] Offline + reconnect handled where the product needs it
- [ ] Loading/error/empty states present

## Stack-specific notes

Everything above applies to any stack. Before building the data layer, check
`tech/<stack>/data-fetching.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/data-fetching.md`) and read it if it exists — it holds the stack's
concrete libraries and patterns. Add new stack-specific lessons there, not here.
