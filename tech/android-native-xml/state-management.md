# State Management (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/state-management/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## One immutable UiState off the ViewModel

The `ViewModel` owns state and exposes a single immutable `UiState` (a `data class`) so the Fragment
never reconstructs "what the screen looks like" from scattered fields. Prefer **StateFlow** —
`MutableStateFlow` privately, `asStateFlow()` publicly — updated with `.update { it.copy(...) }`.
LiveData is fine on existing code; both survive config changes.

```kotlin
data class ProfileUiState(val loading: Boolean = true, val name: String = "", val error: String? = null)

private val _state = MutableStateFlow(ProfileUiState())
val state: StateFlow<ProfileUiState> = _state.asStateFlow()
```

## Collect safely in the Fragment

Collect a `StateFlow` inside `repeatOnLifecycle(STARTED)` on `viewLifecycleOwner.lifecycleScope`
(why: it stops collection when the view is stopped, avoiding leaks and wasted work in the
background, and restarts it on return). LiveData: `observe(viewLifecycleOwner) { … }` — always
`viewLifecycleOwner`, never the Fragment. Render every field through **ViewBinding**; treat render
as a pure function of `UiState`.

```kotlin
viewLifecycleOwner.lifecycleScope.launch {
    viewLifecycleOwner.repeatOnLifecycle(Lifecycle.State.STARTED) {
        viewModel.state.collect { render(it) }
    }
}
```

## Events flow the other way

User intent goes back as plain `ViewModel` functions (`onSubmit()`, `onRetry()`), not by the Fragment
mutating state. For one-shot effects (navigate, snackbar) expose a `Channel`/`SharedFlow` consumed in
the same `repeatOnLifecycle` block, or fold a consumed flag into `UiState` — never a plain public
`MutableStateFlow` the Fragment writes to.

## Survive process death

`StateFlow`/`viewModelScope` survive config changes but **not** process death. Persist the minimal
key (a selected id, a draft) in **`SavedStateHandle`** — injected into the `@HiltViewModel`
constructor — and read Safe Args navigation arguments through the same handle by their argument name.
Restore rich data from the repository, not from a giant saved blob.

## Two-way binding (optional) and scope hygiene

For form-heavy screens, DataBinding's two-way `@={viewModel.query}` binds an input straight to a
`MutableLiveData`/observable and back (enable `dataBinding` — see `forms-validation.md`); otherwise
one-way ViewBinding + explicit events is simpler. Run work in **`viewModelScope`** and **inject the
dispatcher** (a `CoroutineDispatcher` provider) rather than hardcoding `Dispatchers.IO`, so tests
run on a test dispatcher. And the recurring rule: ViewBinding observed via `viewLifecycleOwner`,
`_binding` nulled in `onDestroyView`.

## Anti-patterns

- Multiple loose `LiveData`/flow fields instead of one immutable `UiState`; the Fragment mutating state.
- Bare `flow.collect` / `observe(this)` without `repeatOnLifecycle` or `viewLifecycleOwner` (leaks, background work).
- Hardcoding `Dispatchers.IO` in the ViewModel instead of an injected dispatcher; launching in `GlobalScope`.
- Relying on `StateFlow` to survive process death instead of `SavedStateHandle` for the minimal keys.
- Reading nav args by raw `Bundle` key instead of Safe Args / `SavedStateHandle`.

## Checklist

- [ ] One immutable `UiState` per screen, exposed as `StateFlow` (or LiveData), rendered via ViewBinding
- [ ] Collected in `repeatOnLifecycle(STARTED)` on `viewLifecycleOwner`; one-shot events via Channel/SharedFlow
- [ ] `SavedStateHandle` holds process-death keys + Safe Args; work runs in `viewModelScope` on an injected dispatcher
- [ ] Binding observed via `viewLifecycleOwner`, `_binding` nulled in `onDestroyView`
