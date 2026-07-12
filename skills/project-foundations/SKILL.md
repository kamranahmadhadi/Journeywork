---
name: project-foundations
description: Project setup foundations for any stack — scaffolding, toolchain pinning, dependency management, environment config, and build basics. Use when initializing a project, configuring build tooling, or understanding how the project builds and runs. Consult whenever a task touches project setup or build tooling.
---

# Project Foundations

## Initialize

Scaffold with the ecosystem's **official** generator or template (framework CLI, IDE wizard, or
starter template) rather than hand-assembling files — official scaffolds encode current best
practice and stay upgradeable. Confirm the generated project builds and runs on every target before
adding anything.

## Defaults to confirm on every new project

- **One version manifest** drives all dependency versions (lockfile, version catalog, requirements
  file). No versions scattered through build files.
- **Compatibility matrix respected**: core toolchain pieces that must move together (language ↔
  framework ↔ build plugins) are pinned as a compatible set.
- **Strict compiler/type settings** on from day one (strict null-safety, strict mode) — retrofitting
  is far more expensive.
- **Linter + formatter** configured before the first feature (see code-quality).
- Document the exact build/run/test commands per target in CLAUDE.md so no session guesses.

## Structure

- Write code in the most shared/portable layer the project has by default; drop to
  platform/environment-specific code only when necessary, behind a small typed boundary
  (see platform-interop and architecture-patterns).
- Keep generated output out of version control; never hand-edit generated files.

## Environment & configuration

- Compile-time or runtime config via the stack's standard mechanism (env files, build config,
  flavors/schemes). One config surface, not several.
- **Never bake real secrets into source or the shipped artifact** — commit an example/placeholder
  file instead, and load real values from the environment or a secret store.

## Anti-patterns

- Platform-specific code or dependencies leaking into the shared/portable layer.
- Hardcoding concurrency/scheduling primitives in logic instead of injecting them (breaks tests).
- Bumping one core dependency without its compatibility partners (build breakage).
- Hand-editing generated build output.

## Checklist

- [ ] App builds and runs on every supported target
- [ ] Versions centralized in one manifest; compatibility matrix respected
- [ ] Strict typing + linter + formatter on from day one
- [ ] Secrets kept out of source and the binary; example config committed

## Stack-specific notes

Everything above applies to any stack. Before initializing, check `tech/<stack>/foundations.md` in
this same `.claude` directory (e.g. `tech/kotlin-multiplatform/foundations.md`) and read it if it
exists — it holds the stack's scaffolding steps, target configuration, and gotchas. Add new
stack-specific lessons there, not here.
