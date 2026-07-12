---
name: code-quality
description: Code quality tooling and standards for any codebase — strict typing, linting, formatting, git hooks, and commit conventions. Use when setting up linting/formatting, enforcing standards, or reviewing code style. Consult for any quality-gate or tooling task.
---

# Code Quality

## Toolchain (pick the ecosystem standard, keep the roles separate)

Every stack has a standard **linter** (static analysis: bugs, complexity, smells) and **formatter**
(layout only). Configure both from day one and keep them separate — the formatter owns style, the
linter owns correctness; don't let one impersonate the other. Examples: ESLint + Prettier (JS/TS),
detekt + ktlint (Kotlin), ruff + black (Python), clippy + rustfmt (Rust), golangci-lint + gofmt (Go),
SwiftLint + SwiftFormat (Swift), RuboCop (Ruby).

- **Strict typing / null-safety** at the compiler level where the language offers it: no non-null
  assertions, no unchecked casts, no `any`-style escape hatches. Turn strict mode on.
- Wire lint + format checks into the project's main verification command so CI and local runs match.
- **Git pre-commit hook** runs the fast checks (format + lint) on staged files. Keep it under a few
  seconds; commit the hook config so every clone gets it.
- **Conventional Commits** for messages.
- **Baselines** for legacy code: absorb today's findings into a baseline file so the gate fails only
  on *new* issues; shrink the baseline opportunistically.

## Standards (why: consistency + reviewable diffs)

- Name things by intent; small, single-purpose functions and components.
- Prefer immutability: immutable values/collections by default; model alternatives as closed
  (sealed/tagged/union) types and handle every variant exhaustively.
- No dead code, commented-out blocks, or stray debug logging in committed code.
- Imports ordered/auto-fixed by the formatter; no wildcard imports unless the style allows it.

## Definition of "passing"

One documented command runs build + lint + format-check + tests, clean, on every target. CI runs the
same command — never a different set of checks locally vs CI. Record the command in CLAUDE.md.

## Anti-patterns

- Suppressing a lint rule inline to "make it pass" without a written justification.
- Escape hatches (`!!`, `as any`, `# type: ignore`, `@Suppress`) to silence the compiler or linter.
- Formatting debates in review (the formatter decides).

## Checklist

- [ ] Linter + formatter configured and clean; build green on all targets
- [ ] Pre-commit hook active on every clone
- [ ] Conventional commits
- [ ] No escape hatches / dead code / debug logging

## Stack-specific notes

Everything above applies to any stack. Before setting up tooling, check `tech/<stack>/code-quality.md`
in this same `.claude` directory (e.g. `tech/kotlin-multiplatform/code-quality.md`) and read it if it
exists — it holds the stack's exact tool versions, wiring, and gotchas. Add new stack-specific
lessons there, not here.
