---
name: platform-interop
description: Platform integration for any app — bridging shared code to platform/native APIs, FFI/interop, permissions, and platform configuration. Use when the portable layer can't do something, when adding platform-specific dependencies, or when writing platform-specific code.
---

# Platform Interop

## When to go platform-specific

Only when a capability isn't available in your shared/portable layer or a maintained cross-platform
library: hardware access, OS services, native SDKs, browser-only APIs. Prefer a maintained
cross-platform library before writing platform code yourself.

## Preferred pattern: interface in shared code + DI

Declare a small **interface in the shared layer**, implement it per platform, and wire the
implementation in via dependency injection. It's testable (swap a fake), allows multiple
implementations, and keeps platform types out of shared code.

- Keep the boundary **small and typed**: platform work happens behind the interface, which accepts
  and returns plain, portable data types — no platform types leaking through.
- If the stack has a dedicated mechanism for per-platform declarations (Kotlin `expect`/`actual`,
  conditional exports, build-time file suffixes like `.ios.ts`/`.web.ts`), use it for the narrow
  cases it fits — a factory function, a constant — and prefer interface + DI for real abstractions.
- Verify any new dependency actually supports **every target** the project ships to before adding it.

## FFI / native interop (when calling into another language)

- Use the stack's official binding mechanism (cinterop, JNI/JNA, N-API, PyBind, wasm imports).
- Bridge async models explicitly — a shared-layer async primitive rarely crosses a language boundary
  unaided; use the ecosystem's bridging tool or expose callback/promise shims.
- Keep the exported surface idiomatic for the *consuming* language, not the producing one.

## Configuration

- Declare permissions/capabilities in each platform's manifest (with usage strings where the
  platform requires them); request at runtime where required, behind the shared interface.
- Keep platforms at feature parity; clearly document platform-only behavior.
- Always state which platform a change affects.

## Anti-patterns

- Writing platform code when a maintained cross-platform library exists.
- Adding a single-platform dependency to the shared layer (breaks the other targets).
- Exposing platform-only or language-only types across the shared boundary.
- Missing permission declarations/usage strings (store rejection, runtime crashes).

## Checklist

- [ ] Maintained cross-platform library considered first
- [ ] Platform behavior behind a shared interface, wired via DI
- [ ] Async bridged explicitly at language boundaries
- [ ] Permissions declared + usage strings present; all targets build; parity documented

## Stack-specific notes

Everything above applies to any stack. Before writing platform code, check
`tech/<stack>/platform-interop.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/platform-interop.md`) and read it if it exists — it holds the stack's
interop mechanics and gotchas. Add new stack-specific lessons there, not here.
