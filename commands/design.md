---
description: Stage 2 of the spec-driven feature workflow — turn an approved PRD into HLD + LLD system design. Stops for your approval.
argument-hint: '<feature-name>'
---

Produce the system design for feature: **$ARGUMENTS**

Run the **solution-architect** agent.

1. Read `docs/prd/<feature>.md`. If it is missing or not marked **Approved**, STOP and tell the user
   to run/approve `/prd` first — do not design against an unapproved PRD.
2. Read CLAUDE.md, skills/system-design/SKILL.md, docs/architecture.md _if it exists_ (a fresh repo
   may not have one yet — proceed without it), and the matching `tech/<stack>/` notes for the
   project's stack where they exist.
3. Produce both, traced to PRD acceptance criteria:
   - `docs/design/<feature>-hld.md` (system context, components, data/state, navigation, deps, risks)
   - `docs/design/<feature>-lld.md` (file plan, types/models, signatures, state shape, test plan)
     Every acceptance criterion must map to at least one design element. Flag any AC you can't satisfy.
4. **STOP.** This is a human review gate. Summarize the architecture and the AC→design traceability
   and ask the user to review. Do **not** start coding.
5. When the user approves, set both design docs' `Status:` field to **Approved** (with the same
   amendment suffix convention as the PRD, if applicable) before handing off. The `/build` gate
   checks this field.

Next step after the user approves: `/build <feature>`.
