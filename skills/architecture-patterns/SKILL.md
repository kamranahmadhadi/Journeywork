---
name: architecture-patterns
description: Project layout, module boundaries, and layering for any app. Use whenever deciding where code goes, how features are organized, or how to keep the app maintainable. Consult before creating new modules or when reviewing structure.
---

# Architecture Patterns

## Feature-first layout

Organize by **feature**, not by technical type. A canonical shape (adapt names to the stack):

```
app/        entry point, root composition, routing/navigation host, DI startup, theme provider
ui/         design system: theme, tokens, shared presentational components
feature/    <feature>/{ui, presentation, domain, data} — one folder per vertical slice
core/       cross-cutting: result/error types, scheduling/dispatch seams, pure utils
data/       shared repositories, network client, persistence
domain/     shared models + use cases (pure, framework-free)
di/         dependency-injection wiring
```

Platform/environment-specific folders (if the stack has them) hold **only** the implementations of
interfaces declared in the shared layer.

## Boundary rules (why: keeps changes local and testable)

- A feature may depend on `ui/`, `core/`, `domain/`, `data/`, `di/`.
- A feature must NOT import another feature's internals. Share via `ui/`, `core/`, `domain/`, or `data/`.
- `domain/`, `core/`, and pure-logic modules are framework-agnostic (no UI framework, no platform
  APIs, no state-holder classes) so they're unit-testable without rendering.
- No business logic in views/components — logic lives in state holders (orchestration) and use
  cases/domain (rules).

## Layering

UI (views/components) → presentation (state holder + immutable state) → domain (use cases, pure) →
data (repositories, I/O) → platform (native APIs, network, storage).
Dependencies point downward only. No circular imports. Shared/portable code never depends on a
platform-specific module.

## When to promote shared code

Promote to `ui/`/`core/`/`domain/` on the _second_ real use, not the first. Avoid premature abstraction.

## Anti-patterns

- A shared/portable module that depends on a platform-only library.
- "utils dumping ground" of unrelated helpers — group by purpose.
- Cross-feature imports creating hidden coupling.
- Views that fetch, transform, and render in one 400-line function.

## Checklist

- [ ] New code lands in the right layer
- [ ] No feature-to-feature internal imports; shared layer free of platform-only deps
- [ ] Logic extracted from views into state holders / use cases
- [ ] No circular dependencies

## Stack-specific notes

Everything above applies to any stack. Before structuring code, check
`tech/<stack>/architecture-patterns.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/architecture-patterns.md`) and read it if it exists — it holds the
stack's concrete layout and boundary rules. Add new stack-specific lessons there, not here.
