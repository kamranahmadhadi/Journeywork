---
name: performance
description: Performance profiling and optimization for any app — render/re-render cost, list performance, startup time, bundle/binary size, and memory. Use when the app is janky, slow to start, or memory-heavy. Consult before and after any optimization (measure first).
---

# Performance

## Rule: measure first

Never optimize without a profile showing the problem. Use the platform's profiler (render/re-render
inspectors, CPU/memory profilers, browser devtools performance panel, native instruments). Get a
before/after number — an optimization without a measurement is a guess.

## Common fixes

- **Re-render cost**: keep component inputs stable (immutable data, memoized values/callbacks),
  defer state reads to the narrowest scope, split large components so invalidation stays local.
- **Lists**: use the framework's virtualized list with **stable keys** (`key = item.id`); keep item
  components light and their inputs stable.
- **Main thread**: move I/O and heavy computation off the UI thread via injected scheduling; drive
  animations through the framework's animated values, not per-frame state updates.
- **Startup**: keep app-entry initialization light; lazy-init DI and heavy modules; use the
  platform's startup optimization (baseline profiles, code splitting, lazy loading).
- **Size/memory**: right-size image assets; watch bundle/binary size in CI; avoid holding large
  decoded assets in memory.

## Anti-patterns

- Sprinkling memoization/stability annotations everywhere without measuring (complexity, little gain).
- Unkeyed lists (lost item identity → wholesale re-render).
- Allocating new objects/closures in hot render paths every frame.
- Sacrificing accessibility or correctness for speed.

## Checklist

- [ ] Profiled before/after with numbers
- [ ] Lists virtualized + keyed; item inputs stable
- [ ] Re-render work minimized; heavy work off the UI thread
- [ ] Startup + bundle/binary size acceptable

## Stack-specific notes

Everything above applies to any stack. Before optimizing, check `tech/<stack>/performance.md` in
this same `.claude` directory (e.g. `tech/kotlin-multiplatform/performance.md`) and read it if it
exists — it holds the stack's profiling tools and known hot spots. Add new stack-specific lessons
there, not here.
