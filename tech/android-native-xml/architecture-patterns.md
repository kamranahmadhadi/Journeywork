# Architecture Patterns (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Single-Activity, Fragment-per-screen

One `Activity` hosts a `NavHostFragment`; each screen is a `Fragment` navigated to via the
Navigation Component (details in `navigation.md`). The `Activity` owns global chrome (toolbar,
bottom nav) and nothing screen-specific. Multi-Activity is acceptable only for legacy islands —
don't grow it. Fragments never talk to each other directly: they navigate through the graph and
share data through a scoped ViewModel or the data layer, never by holding a sibling reference.

## MVVM — the Fragment is a thin view

The `Fragment` observes immutable state off the `ViewModel` and renders it through **ViewBinding**;
it forwards user intent by calling `ViewModel` functions. No business logic, no I/O, no branching on
domain rules in the Fragment/Activity — those hold view code only. The ViewModel exposes one
`UiState` (StateFlow/LiveData — see `state-management.md`), survives config changes, and knows
nothing about `View`/`Context`. Keep Android framework types out of the ViewModel so it stays unit-testable.

## Layering — dependencies point downward

- **UI**: `Fragment` + `ViewModel`. Renders state, emits events.
- **Domain** (optional but preferred once logic grows): use-case classes (`GetUserProfileUseCase`)
  holding one operation each — pure Kotlin, no Android deps.
- **Data**: a `Repository` is the **single source of truth**, mediating Room + Retrofit (see
  `data-fetching.md`) and exposing domain models via suspend functions / `Flow`.

UI → domain → data only. The data layer never imports UI; domain never imports Android framework
types. This is what keeps the ViewModel and use cases testable without a device.

## Hilt for wiring

`@HiltAndroidApp` on the `Application`; `@AndroidEntryPoint` on the **Activity and every Fragment**
that needs injection; `@HiltViewModel` with `@Inject constructor` on ViewModels, obtained via
`by viewModels()` / `by hiltNavGraphViewModels(R.id.…)`. Bind interfaces (repository, dispatcher
provider) in `@Module`s so tests can swap fakes.

```kotlin
@HiltViewModel
class ProfileViewModel @Inject constructor(
    private val getProfile: GetUserProfileUseCase,
) : ViewModel() { /* exposes UiState */ }
```

## The ViewBinding lifecycle gotcha

A `Fragment` outlives its view (back stack). Inflate binding in `onCreateView`, observe with
**`viewLifecycleOwner`** (never `this`/the Fragment), and **null the backing field in
`onDestroyView`** — otherwise you leak the whole view hierarchy.

```kotlin
private var _binding: FragmentProfileBinding? = null
private val binding get() = _binding!!

override fun onCreateView(i: LayoutInflater, c: ViewGroup?, s: Bundle?) =
    FragmentProfileBinding.inflate(i, c, false).also { _binding = it }.root

override fun onDestroyView() { super.onDestroyView(); _binding = null }
```

## Anti-patterns

- Business logic, networking, or DB access in a `Fragment`/`Activity` instead of ViewModel/domain/data.
- Holding `Context`/`View`/binding references in the ViewModel (leaks + untestable).
- Observing flows/LiveData with the Fragment (`this`) instead of `viewLifecycleOwner`, or forgetting to null `_binding`.
- Fragment→Fragment coupling (finding a sibling, calling its methods) instead of navigating + a shared/data source.
- The data layer or domain importing UI/Android framework types; upward dependencies.

## Checklist

- [ ] Single-Activity hosts Fragments via Navigation; no screen-per-Activity growth, no Fragment→Fragment refs
- [ ] Fragments/Activities are view-only; logic lives in ViewModel → use case → repository (single source of truth)
- [ ] Hilt wired: `@HiltAndroidApp`, `@AndroidEntryPoint` on Activity + Fragments, `@HiltViewModel`
- [ ] ViewBinding observed via `viewLifecycleOwner` and nulled in `onDestroyView`
