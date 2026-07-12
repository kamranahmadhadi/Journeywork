---
name: state-management
description: Client/UI state management for any app using unidirectional data flow — immutable state from dedicated state holders, with the data layer owning server state. Use when designing state holders, deciding where state lives, or fixing state bugs. Consult before adding any shared state.
---

# State Management (Unidirectional Data Flow)

## Decision rule (read first)

- **Server data** → the data layer (repository or query-cache library), exposed as an observable
  stream. The UI subscribes; it doesn't own it long-term.
- **Ephemeral UI state** (text field, toggle) → local to the component.
- **Screen state** → one dedicated state holder (ViewModel/store/reducer) exposing a single
  **immutable** state object the UI observes.
- **Cross-screen client state** (session, theme, settings) → a DI-provided shared holder/store.

## Unidirectional data flow (why: predictable, testable, no shared mutability)

- One immutable state object per screen; the holder updates it by producing a new value
  (copy/spread/reducer), never by mutating in place.
- Events go **in** as functions/actions; state comes **out** as an observable stream. No two-way binding.
- Compute derived values on read (memoized/selector), don't store them — stored derivations drift
  out of sync.
- Type everything; no escape hatches. Inject schedulers/dispatchers/executors rather than
  hardcoding them, so tests control time and threading.

## Persistence

Persist through the data layer with a schema `version` + migration path. Never persist tokens/PII in
plain storage — secure storage only (see persistence-storage).

## Anti-patterns

- Parking long-lived server responses in UI state (stale data, manual invalidation) — the data layer
  owns them; the UI subscribes.
- Exposing mutable state objects or setters to the UI (uncontrolled mutation).
- Storing derived values that drift out of sync.
- Hardcoding threading/scheduling primitives instead of injecting them (breaks tests).

## Checklist

- [ ] Server data lives behind the data layer, not parked in UI state
- [ ] One immutable state object per screen, exposed read-only
- [ ] Persisted state is versioned + migratable
- [ ] No secrets persisted in plain storage; scheduling injected

## Stack-specific notes

Everything above applies to any stack. Before designing state, check
`tech/<stack>/state-management.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/state-management.md`) and read it if it exists — it holds the stack's
state-holder APIs and gotchas. Add new stack-specific lessons there, not here.
