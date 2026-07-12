
# Legacy Onboarding & Upgrades

> **Kotlin Multiplatform (Compose) supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Step 1 — Audit before touching anything (why: avoid breaking the unknown)

Produce `docs/audit.md` covering:

- Kotlin / AGP / Gradle / Compose-Multiplatform versions and their compatibility.
- Target list (`androidLibrary`, `iosArm64`, `iosSimulatorArm64`, …) and `commonMain` vs platform-code split; `expect`/`actual` coverage.
- Dependency risk: Android-only libs sitting where they can't go multiplatform, unmaintained/deprecated deps.
- Architecture: structure, boundaries, business logic in composables, dead code.
- Tests: what exists in `commonTest`, coverage of critical paths.
- Platform config: signing, permissions, iOS framework integration approach (direct/CocoaPods/SPM), custom platform code.
- Build health: does it build + run on **both** platforms right now?

## Step 2 — Stabilize

Get a green build on both platforms + a smoke test first. Add characterization tests around critical
paths in `commonTest` before refactoring (a safety net).

## Step 3 — Upgrade

Respect the **Kotlin ↔ Compose-Multiplatform ↔ compose-compiler ↔ AGP** compatibility matrix — these
move as a set. Upgrade in small, buildable steps via the version catalog; run the app on both platforms
between steps.

## Step 4 — Improve incrementally

Migrate toward the golden stack one concern at a time, each change small, reversible, and verified.
Respect existing conventions until a migration is explicitly agreed.

## Anti-patterns

- Refactoring before the audit / before a green build on both platforms.
- Bumping Kotlin without the matching Compose/compiler/AGP versions.
- Changing conventions silently mid-codebase.

## Checklist

- [ ] docs/audit.md written
- [ ] Green build + smoke test on both platforms established
- [ ] Upgrades sequenced per the compatibility matrix + verified per step
- [ ] Improvements small and reversible
