---
description: Stage 1 of the spec-driven feature workflow — turn a requirement into a reviewable PRD. Stops for your approval.
argument-hint: '<requirement>'
---

Write a PRD for this requirement: **$ARGUMENTS**

Run the **product-analyst** agent.

1. Read CLAUDE.md, skills/prd/SKILL.md, and docs/architecture.md _if it exists_ (skip it on a fresh repo — don't block on a missing file).
2. Produce `docs/prd/<feature>.md` with numbered, testable acceptance criteria, non-goals, and
   explicit assumptions. Ask at most 1–2 clarifying questions only if a criterion would be a pure guess.
3. **STOP.** This is a human review gate. Summarize the acceptance criteria and assumptions and ask
   the user to review/edit. Do **not** start design.
4. When the user approves, set the PRD's `Status:` field to **Approved** (or
   `Approved (incl. amendment AC-x–AC-y)` when approving an amendment — see the amendment convention
   in skills/prd/SKILL.md) before handing off. The `/design` gate checks this field.

Next step after the user approves: `/design <feature>`.
