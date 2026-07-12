---
name: legacy-onboarding
description: Auditing, upgrading, and safely enhancing an EXISTING codebase in any language or framework. Use when handed an unfamiliar codebase, planning a toolchain/framework upgrade, or paying down tech debt. Consult FIRST before editing any existing project — the audit precedes all changes.
---

# Legacy Onboarding & Upgrades

## Step 1 — Audit before touching anything (why: avoid breaking the unknown)

Produce `docs/audit.md` covering:

- Language, framework, and build-tool versions — and whether they are mutually compatible.
- Targets/environments the project ships to (platforms, browsers, runtimes) and whether each builds.
- Dependency risk: unmaintained or deprecated packages, pinned-ancient versions, packages that block
  an upgrade path, licensing surprises.
- Architecture: structure, boundaries, layering violations, business logic living in the view layer,
  dead code.
- Tests: what exists, what framework, coverage of critical paths, whether the suite is green.
- Configuration: secrets handling, environment config, signing/deploy credentials, CI health.
- Build health: does it build and run on **every** supported target right now?

## Step 2 — Stabilize

Get a green build on all targets plus a smoke test first. Add characterization tests around critical
paths before refactoring (a safety net that captures current behavior, right or wrong).

## Step 3 — Upgrade

Every ecosystem has a **compatibility matrix** — versions that must move together (e.g. language ↔
framework ↔ build plugin, or runtime ↔ framework ↔ type definitions). Identify it before bumping
anything; upgrading one piece usually forces matching versions of its partners. Upgrade in small,
buildable steps through one central version manifest (lockfile, version catalog, requirements file);
run the app on every target between steps.

## Step 4 — Improve incrementally

Migrate toward the project's target conventions one concern at a time, each change small, reversible,
and verified. Respect existing conventions until a migration is explicitly agreed.

## Anti-patterns

- Refactoring before the audit / before a green build on all targets.
- Bumping a core dependency without its compatibility partners.
- Changing conventions silently mid-codebase.

## Checklist

- [ ] docs/audit.md written
- [ ] Green build + smoke test on all targets established
- [ ] Upgrades sequenced per the ecosystem's compatibility matrix + verified per step
- [ ] Improvements small and reversible

## Stack-specific notes

Everything above applies to any stack. Before acting, check `tech/<stack>/legacy-onboarding.md` in
this same `.claude` directory (e.g. `tech/kotlin-multiplatform/legacy-onboarding.md`) and read it if
it exists — it holds the stack's concrete version matrix and audit points. Add new stack-specific
lessons there, not here.
