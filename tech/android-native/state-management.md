# State Management (ViewModel + StateFlow, UDF)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/state-management/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Where does this state live? (decision rule)

- **Server/persisted data** → a `Flow` exposed from the repository; never cache it a second time in the ViewModel.
- **Ephemeral UI state** (scroll position, text field, expanded/collapsed, animation) → `remember { }` in the composable, or `rememberSaveable { }` if it must survive rotation/process death.
- **Screen state** (what the user sees for this screen) → the `ViewModel`, exposed as **one immutable `UiState`** via `StateFlow`.
- **Cross-screen shared state** → a DI-provided holder (a `@Singleton` or nav-graph-scoped class), not a static object and not a shared ViewModel across unrelated screens.

If it's derived from other state, don't store it — compute it (see `derivedStateOf`).

## Unidirectional data flow

One immutable state object out, events in as function calls — no two-way binding. Update atomically with `update { }`:

```kotlin
data class HomeUiState(val items: List<Item> = emptyList(), val isLoading: Boolean = false)

@HiltViewModel
class HomeViewModel @Inject constructor(
    repo: NewsRepository,
    @IoDispatcher private val io: CoroutineDispatcher,
) : ViewModel() {
    private val _uiState = MutableStateFlow(HomeUiState())
    val uiState: StateFlow<HomeUiState> = _uiState.asStateFlow()

    fun onRefresh() = viewModelScope.launch(io) {
        _uiState.update { it.copy(isLoading = true) }
        // ...
    }
}
```

Prefer `.stateIn(viewModelScope, WhileSubscribed(5_000), initial)` to project a repository `Flow` into a `StateFlow` — it stops upstream work 5s after the last collector leaves.

## Collect on the UI, safely

Collect with **`collectAsStateWithLifecycle()`** (from `androidx.lifecycle:lifecycle-runtime-compose`), *not* `collectAsState()` — the former stops collecting when the app is backgrounded, avoiding wasted work and stale updates.

```kotlin
val state by viewModel.uiState.collectAsStateWithLifecycle()
```

Use `derivedStateOf { }` for values computed from other Compose state (e.g. `isButtonEnabled` from a text field) so recomposition triggers only when the *result* changes, not on every keystroke.

## Surviving process death & one-shot events

- **`SavedStateHandle`** — injected into the ViewModel; survives system-initiated process death (which `rememberSaveable` alone does not fully cover for ViewModel-held state). It also carries **typed navigation arguments** (`savedStateHandle.toRoute<DetailRoute>()`).
- **`viewModelScope`** launches on an **injected dispatcher**, never `Dispatchers.IO` hardcoded — keeps the ViewModel unit-testable with a `TestDispatcher`.
- **One-shot events** (snackbar, navigate-once) — don't put them in `UiState` where they'd re-fire on rotation. Model them as consumable state (a flag you reset) or a channel/`SharedFlow`; prefer folding the outcome into `UiState` where you can.

## Anti-patterns

- `collectAsState()` instead of `collectAsStateWithLifecycle()` — keeps collecting while backgrounded.
- Multiple `MutableStateFlow`s per screen instead of one immutable `UiState` — causes inconsistent intermediate frames.
- `_uiState.value = _uiState.value.copy(...)` under concurrency — use `update { }` for atomic read-modify-write.
- Mutable state (`MutableList`, `var`) inside `UiState`; Compose can't reliably detect the change.
- Hardcoding `Dispatchers.IO` in `viewModelScope.launch` instead of an injected dispatcher.
- Firing navigation/snackbars from state that replays after rotation.

## Checklist

- [ ] Each screen exposes one immutable `UiState` via `StateFlow`; events are functions in
- [ ] UI collects with `collectAsStateWithLifecycle()`; updates use `update { it.copy(...) }`
- [ ] `SavedStateHandle` covers process-death state and typed nav args
- [ ] `viewModelScope` runs on an injected dispatcher; derivations use `derivedStateOf`
