
# Performance

> **Kotlin Multiplatform (Compose) supplement** to `skills/performance/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Rule: measure first

Never optimize without a profile showing the problem. Tools: **Compose recomposition counts** (Layout
Inspector) + **composition tracing**, the **Android Studio profiler** (CPU/memory), and **Xcode
Instruments** for the iOS build (Time Profiler, Allocations). Get a before/after number.

## Common fixes

- **Recomposition**: make parameters stable — `@Immutable`/`@Stable` data, immutable collections (`kotlinx.collections.immutable` `ImmutableList`), stable lambdas (`remember`). Defer state reads to lambda modifiers / `derivedStateOf`. Split large composables.
- **Lists**: `LazyColumn`/`LazyRow`/`LazyVerticalGrid` with stable `key = { it.id }`; keep item composables light and their inputs stable.
- **Main thread**: run work on an injected dispatcher (`Default`/`IO`); never block the main thread; animate via `Animatable` + deferred reads, not per-frame recomposition.
- **Startup**: keep `App()` init light; lazy Koin definitions; consider **Baseline Profiles** (Android). 
- **Size/memory**: right-size image assets; keep the iOS `Shared` framework lean (static); avoid huge in-memory bitmaps. Use compose-resources for asset loading.

## Anti-patterns

- Sprinkling `remember`/`@Stable` everywhere without measuring (complexity, little gain).
- Unkeyed lazy lists (lost item identity → over-recomposition).
- Allocating lambdas/objects in hot composables every recomposition.

## Checklist

- [ ] Profiled before/after with numbers
- [ ] Lazy lists keyed; item inputs stable/immutable
- [ ] Recomposition minimized via stable params + deferred reads
- [ ] Startup + binary/framework size acceptable
