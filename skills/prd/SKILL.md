---
name: prd
description: How to write a Product Requirements Document for a feature in any app — structure, numbered testable acceptance criteria, non-goals, and assumptions. Use when turning a requirement into a reviewable spec before any design or code.
---

# PRD (Product Requirements Document)

A PRD is the contract the whole feature is built and verified against. It describes **what** and
**why**, never **how**. It lives at `docs/prd/<feature>.md` and is approved by a human before design.

## Golden rules

- **Implementation-agnostic.** No component names, libraries, or file paths. Those belong in the design.
- **Every acceptance criterion is numbered and testable.** One observable behavior per criterion,
  verifiable pass/fail by a person or an automated test. No "fast", "intuitive", "robust" without a number.
- **Cover the unhappy paths.** Loading, error, empty, offline, and edge cases are acceptance criteria,
  not footnotes.
- **Make scope explicit.** Anything deliberately excluded goes under Non-goals so it can't creep in.
- **Record assumptions** instead of guessing — the reviewer corrects them at the gate.

## Template

```markdown
# PRD: <Feature name>

- **Status:** Draft | Approved
- **Author:** product-analyst
- **Date:** <YYYY-MM-DD>

## 1. Problem / motivation

Who has what need, and why it matters. One short paragraph.

## 2. Goals

- The outcomes this feature must achieve (bulleted, outcome-oriented).

## 3. Non-goals

- Explicitly out of scope for this feature.

## 4. Users & key scenarios

Primary user(s) and the 1–3 scenarios they walk through.

## 5. Acceptance criteria

Numbered, each independently verifiable. This is what the feature is verified against.

- **AC-1:** Given <context>, when <action>, then <observable result>.
- **AC-2:** ...
- **AC-3 (error):** When <failure>, the user sees <specific error state> and can <recovery>.
- **AC-4 (empty):** When there is no data, the screen shows <empty state>.
- **AC-5 (a11y):** Interactive elements expose role + label; touch/click targets meet the platform minimum.

## 6. Assumptions

- Things taken as true that the reviewer should confirm or correct.

## 7. Open questions

- Anything still unresolved (ideally none by approval time).
```

## Amendments (changing an approved PRD)

A change to an approved PRD is an **amendment**, not a rewrite — approved ACs are never renumbered
or silently edited, so existing design/verification traceability stays valid.

- Append the new criteria with **fresh AC numbers** in their own amendment section.
- While the amendment awaits review:
  `Status: Draft — base (AC-1–AC-N) approved & built; amendment AC-X–AC-Y in §Z pending review.`
- After the user approves it: `Status: Approved (incl. amendment AC-X–AC-Y)`.
- Design docs follow the same convention; an as-built correction to an approved design is annotated
  in place (pointing to where it was decided), never erased.

## Acceptance-criteria checklist (before handing to review)

- Each AC is a single behavior, phrased Given/When/Then where it helps.
- Each AC is observable from outside the code (UI, navigation, stored value, network call).
- Loading, error, and empty states each have at least one AC.
- Accessibility has at least one AC (per CLAUDE.md non-negotiables, if defined).
- No AC describes implementation. If it names a library or component, move it to the design.
