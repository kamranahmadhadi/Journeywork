---
name: domain-core
description: Building a pure, deterministic business-rules core in any language — pure functions, injected randomness/time, closed result types, serializable state, and exhaustive decision-table tests. Use when the app has real domain logic (game rules, pricing, scheduling, workflows, calculations) that must be correct, testable, and reusable.
---

# Domain Core (pure business rules)

When an app's complexity is **rules** — game logic, pricing, eligibility, scheduling, workflow
state — keep those rules in a pure core, isolated from UI and platform. This is what makes them
exhaustively testable, portable (the same rules can run on a server later), and safe to change.

## The cardinal rule: a pure core with no framework/platform imports

The rules modules depend only on the language's standard library and the domain models. No UI
framework, no platform APIs, no state-holder classes, no I/O. Pure means:

- **Functions take inputs and return new values.** No mutation — produce updated copies; never
  reassign a parameter or mutate a collection that escapes.
- **No hidden state, no side effects, no direct calls to randomness or the clock** inside a rule.
  Non-determinism is an **injected seam**: a one-method `RandomSource`/`Clock` interface whose
  production implementation wraps the stdlib and whose test implementation returns a scripted
  sequence.
- **The dependency arrow points one way**: state holder → domain core, never the reverse. The state
  holder performs side effects and feeds results *back into* the pure layer as data.
- **State is plain serializable data** — records/data classes of primitives, enums, and lists. No
  object instances with behavior, no functions inside state. It must survive a JSON round-trip
  unchanged: that's what makes save/restore, undo, sync, and server-side reuse possible later. Need
  a keyed lookup at runtime? **Derive** it from the serializable state; don't store it.

## Rules as a pure reducer

Model the decision flow as a single pure decision point: `reduce(state, action, ctx) -> result`.

- **One reducer, exhaustive matching.** Actions form a closed (sealed/tagged/union) type; handle
  every variant with the language's exhaustiveness mechanism — a missed case should be a
  compile-time (or lint-time) error, never a silent default branch. Don't add a catch-all
  `else`/`default` that defeats the check.
- **Guards return state unchanged.** An illegal action for the current state returns the state
  untouched (or a typed `Illegal(reason)` result) — not an exception. Crashing on bad input turns a
  logic bug into an outage.
- **Results are closed types too** — `Ok(...) | Illegal(reason)` — so call sites must handle both
  branches.

## Derive presentation values, don't store them

Positions, formatted amounts, layout geometry — derive them from domain state via pure functions at
render time; never store a derived value in domain state where it can drift. If the derivation
involves continuous scaling (geometry, currency conversion), keep full precision internally and
round **once at the final output boundary**, never in intermediate steps — accumulated rounding is a
classic alignment/off-by-a-cent bug.

## Testing the core

- Co-located unit tests mirror every pure module; they call functions directly with crafted inputs —
  no rendering, no mocks of your own code.
- **Determinism via injection**: drive tests with scripted random/clock seams so a fixed input
  sequence produces identical behavior. Compare floats with a tolerance, not equality.
- A new rule isn't done until its **decision table** is covered: every legal/illegal combination,
  boundary values, and each closed-type branch.

## Traceability

Where the project uses PRDs, rule code cites its acceptance criteria inline (`// AC-22`) and dates
amendments. Preserve those cites when editing — they're how a reviewer maps code back to the spec.

## Anti-patterns

- Importing UI/platform/state-holder code into a rules module.
- Mutating domain state in place instead of returning new values.
- Calling randomness/the clock directly inside a rule instead of an injected seam.
- A catch-all `else` on a closed-type match (defeats compiler exhaustiveness).
- Throwing on illegal actions instead of returning state unchanged / a typed error.
- Storing derived or non-serializable data inside domain state.

## Checklist

- [ ] Rules live in a pure module (no framework/platform imports) and return new values
- [ ] Randomness/time injected, not called directly
- [ ] Reducer matching is exhaustive; illegal actions no-op or return typed errors
- [ ] State is serializable and JSON-round-trippable
- [ ] Deterministic tests cover the decision table
- [ ] Spec cites (AC numbers) preserved where the project uses them

## Stack-specific notes

Everything above applies to any language. A complete worked example (an offline Ludo game engine in
Kotlin Multiplatform — reducer, injected dice, derived board geometry) lives at
`tech/kotlin-multiplatform/game-engine-ludo.md`; read it as a model even if your stack differs.
