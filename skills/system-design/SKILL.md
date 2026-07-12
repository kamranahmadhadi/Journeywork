---
name: system-design
description: How to turn an approved PRD into a system design for any app — a High-Level Design (HLD) and a Low-Level Design (LLD), each traced back to PRD acceptance criteria. Use after a PRD is approved and before writing code.
---

# System Design (HLD + LLD)

The design translates an **approved** PRD into a buildable plan. It is reviewed by a human before
code. Every design decision must trace to a PRD acceptance criterion — if it serves no AC, it's
gold-plating; cut it or raise it as an open question.

Two documents, reviewed together in one gate:

- `docs/design/<feature>-hld.md` — the shape of the solution.
- `docs/design/<feature>-lld.md` — the detail a developer codes from without guessing.

Respect CLAUDE.md (the project's stack and conventions) and, when present, `docs/architecture.md`
(existing boundaries). On a fresh repo with no architecture doc yet, treat CLAUDE.md's stack and
source layout as the boundaries. Deviations must be justified in writing.

## HLD template

```markdown
# HLD: <Feature name>

- **Traces PRD:** docs/prd/<feature>.md
- **Status:** Draft | Approved

## 1. Overview

What we're building, in 3–5 sentences.

## 2. System context

Where this lives in the app: which feature slice/module, what it touches (data layer, routing,
backend, external services). A simple diagram (ascii/mermaid) of the main components and data flow.

## 3. Components

The major pieces (screens/views, state holders, services, use cases, repositories) and each one's
responsibility.

## 4. Data flow & state

- Server state vs client state: what lives where and why.
- What is persisted (key-value, database, secure storage) and why.

## 5. Navigation / entry points

New routes/screens/endpoints and where they hang in the existing graph or API surface.

## 6. Platform & external dependencies

Any new library, service, or platform-specific work, with a one-line justification and a
compatibility check against the project's targets.

## 7. Risks / trade-offs

Decisions made, alternatives rejected, and why.

## 8. Traceability

Map each major design element back to the AC(s) it satisfies (AC-1 → screen X, AC-3 → error state in
the state holder).
```

## LLD template

```markdown
# LLD: <Feature name>

- **Traces:** docs/design/<feature>-hld.md → docs/prd/<feature>.md
- **Status:** Draft | Approved

## 1. File plan

Every file to be created or changed, following the project's layout conventions, with a one-line
purpose each.

## 2. Types & models

Key types in the project's language: domain models, DTOs with their validation/serialization,
result/error types. Strictly typed — no escape hatches.

## 3. Function & interface signatures

The important signatures (use cases, repository/service methods, state-holder events) and what each
returns. Enough that coding is mechanical.

## 4. State shape

The screen/module's state model (fields), the events that mutate it, and how the UI observes it.

## 5. Error & edge handling

Concretely how each error/empty/loading AC is implemented (which state field, which UI branch).

## 6. Test plan

The unit/integration tests (and E2E flow if critical-path) that will prove each AC.

## 7. Traceability

Table: AC-N → file(s)/function(s) that implement it → test that proves it.
```

## Rules

- One arrow from every AC to something in the design. Untraced ACs mean the design is incomplete;
  untraceable design means it's out of scope.
- Don't invent requirements the PRD didn't state — raise them as open questions for the reviewer.
- Keep the LLD detailed enough that feature-developer writes code, not decisions.
- Post-approval changes follow the amendment-status convention in skills/prd/SKILL.md: append, never
  renumber; annotate as-built corrections in place rather than erasing the decision history.
