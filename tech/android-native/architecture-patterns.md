# App Architecture (layers, modules, Hilt)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The three layers (official Android app architecture)

Follow Google's recommended layering top-to-bottom, dependencies pointing **downward only**:

- **UI layer** — `@Composable` screens (stateless where possible) driven by a `ViewModel` that exposes one immutable `UiState` via `StateFlow`. Composables never touch a repository or data source directly; they read state and send events up to the ViewModel.
- **Domain layer (optional)** — plain use-case classes (`class GetTrendingUseCase @Inject constructor(...)`, one public `operator fun invoke`). Add it only when logic is shared across ViewModels or a ViewModel gets fat — don't scaffold empty pass-through use cases.
- **Data layer** — **repositories are the single source of truth**, mediating one or more data sources (Room DAO, Retrofit service, DataStore). The rest of the app depends on the repository *interface*, never on Retrofit/Room types.

Expose data as `Flow`; keep DTOs, entities, and domain models as distinct types and map between them at the layer boundary.

## Modularization (why: build speed + enforced boundaries)

Small app → **feature-first packages** in `:app` (`feature/home/`, `feature/detail/`, `core/`). It grows → **module per feature**:

- `:app` — wires everything, hosts the `NavHost` and `Application`.
- `:core:*` — `:core:ui`, `:core:designsystem`, `:core:network`, `:core:database`, `:core:common`.
- `:feature:*` — self-contained; depends on `:core:*` but **never on another `:feature`**. Cross-feature navigation goes through route contracts in a shared module, not a direct dep.
- `:data` (or `:core:data`) — repositories + data sources.

Gradle enforces what code review can't: a feature module simply can't import another feature's internals.

## Hilt wiring

```kotlin
@HiltAndroidApp class MyApp : Application()

@AndroidEntryPoint class MainActivity : ComponentActivity() { /* setContent { } */ }

@Module @InstallIn(SingletonComponent::class)
object DataModule {
    @Provides @Singleton
    fun provideRepo(api: Api, db: AppDatabase): NewsRepository = NewsRepositoryImpl(api, db.dao())
}

@HiltViewModel
class HomeViewModel @Inject constructor(private val repo: NewsRepository) : ViewModel()
```

Bind interface→impl with `@Binds` in an `abstract class` module (cheaper than `@Provides`). Retrieve the ViewModel in Compose with `hiltViewModel()`, scoped to the nav back-stack entry. Constructor-inject everything, including the `CoroutineDispatcher` (via a qualifier) so tests can swap it.

## Anti-patterns

- Composables or ViewModels calling Retrofit/Room directly, bypassing the repository.
- Passing Room `@Entity` or Retrofit DTO types up into the UI instead of a domain/UI model.
- `@Singleton` on stateful, screen-scoped objects — leaks state across the app; scope deliberately.
- Feature modules depending on each other's internals instead of a shared route/api contract.
- Field injection (`@Inject lateinit var`) where constructor injection is possible.
- Empty use cases that only forward one repository call — add the domain layer when it earns its keep.

## Checklist

- [ ] Dependencies point downward only (UI → domain → data); UI never touches a data source
- [ ] Repositories are the single source of truth; DTO/entity/domain models are mapped, not shared
- [ ] Hilt wired: `@HiltAndroidApp`, `@AndroidEntryPoint`, `@Module @InstallIn`, `@HiltViewModel`
- [ ] No feature-to-feature internal dependencies; cross-feature access via shared contracts
