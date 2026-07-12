
# Architecture Patterns

> **Kotlin Multiplatform (Compose) supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Feature-first layout (inside `shared/src/commonMain/kotlin/com/ludo/kinetic/`)

```
app/        App() root, NavHost, DI start, theme provider
ui/         design system: theme, tokens, typography, shared composables
feature/    <feature>/{ui, presentation, domain, data}
core/       cross-cutting: Result/error types, dispatchers, utils (pure)
data/       shared repositories, network (ktor), persistence (sqldelight/settings)
domain/     shared models + use cases (pure Kotlin)
di/         Koin modules
```

`androidMain`/`iosMain` hold **only** the `actual` implementations of `commonMain` `expect` declarations.

## Boundary rules (why: keeps changes local and testable)

- A feature may depend on `ui/`, `core/`, `domain/`, `data/`, `di/`.
- A feature must NOT import another feature's internals. Share via `ui/`, `core/`, `domain/`, or `data/`.
- `domain/`, `core/`, and pure-logic packages are framework-agnostic (no Compose, no platform, no ViewModel) so they're unit-testable in `commonTest` without rendering.
- No business logic in composables — logic lives in ViewModels (orchestration) and use cases/engine (rules).

## Layering

UI (composables) → presentation (ViewModel + immutable UiState) → domain (use cases, pure) → data (repositories, I/O) → platform (`expect`/`actual`, network/storage).
Dependencies point downward only. No circular imports. `commonMain` never depends on a platform source set.

## When to promote shared code

Promote to `ui/`/`core/`/`domain/` on the _second_ real use, not the first. Avoid premature abstraction.

## Anti-patterns

- A `commonMain` package that depends on an Android-only library.
- "utils dumping ground" of unrelated helpers — group by purpose.
- Cross-feature imports creating hidden coupling.
- Composables that fetch, transform, and render in one 400-line function.

## Checklist

- [ ] New code lands in the right layer
- [ ] No feature-to-feature internal imports; `commonMain` free of platform-only deps
- [ ] Logic extracted from composables into ViewModel/use cases
- [ ] No circular dependencies
