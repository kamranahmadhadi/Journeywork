
# State Management (ViewModel + StateFlow, UDF)

> **Kotlin Multiplatform (Compose) supplement** to `skills/state-management/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Decision rule (read first)

- **Server data** → repository (Ktor/SQLDelight), exposed as `Flow`. The UI collects; it doesn't own it long-term.
- **Ephemeral UI state** (text field, toggle) → `remember`/`rememberSaveable` locally in the composable.
- **Screen state** → a `ViewModel` exposing one immutable `UiState` via `StateFlow`.
- **Cross-screen client state** (session, theme, settings) → a Koin-provided holder exposing `StateFlow`.

## Unidirectional data flow (why: predictable, testable, no shared mutability)

- One immutable `data class UiState`; the ViewModel updates it via `MutableStateFlow.update { it.copy(...) }`.
- Events go **in** as ViewModel functions; state comes **out** as `StateFlow`. No two-way binding.
- The composable collects with `collectAsStateWithLifecycle()` (lifecycle is real on iOS — mapped to `UIViewController` events); compute view-only derivations with `derivedStateOf` or in the ViewModel — don't store derived state.
- Obtain the ViewModel with an initializer — `viewModel { GameViewModel(...) }` or Koin's `koinViewModel()`. A no-arg `viewModel()` **fails on non-JVM targets** (no reflective instantiation in common code).
- Type everything; no `!!`. Launch work in `viewModelScope` on an **injected** dispatcher.

## Persistence

Persist via a repository over multiplatform-settings/DataStore (KV) or SQLDelight (relational), with a
schema `version` + migration. Never persist tokens/PII here — secure storage only (see persistence-storage).

## Anti-patterns

- Parking long-lived server responses in `UiState` (stale data, manual invalidation) — keep them in the repository.
- Exposing `MutableStateFlow` or mutable fields to the UI (uncontrolled mutation).
- Storing derived values that drift out of sync.
- Hardcoding `Dispatchers.Main`/`Default` instead of injecting them (breaks tests + iOS).

## Checklist

- [ ] Server data lives behind a repository, not parked in UiState
- [ ] One immutable UiState per screen, exposed read-only as StateFlow
- [ ] Persisted state is versioned + migratable
- [ ] No secrets persisted; dispatchers injected
