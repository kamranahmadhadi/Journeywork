---
description: Stage 3 of the spec-driven feature workflow — build the feature from approved design, agent code-review, then verify against the PRD. No human gate until you run the app.
argument-hint: '<feature-name>'
---

Build feature: **$ARGUMENTS**

Act as the **orchestrator** from the main conversation, delegating each step to specialist agents
via the Agent tool. Do not spawn the orchestrator agent itself — subagents cannot delegate further,
so coordination must stay at the top level. The PRD and design are already human-approved; code
review and conformance are automated. Drive a TodoWrite plan and report progress.

1. **Preconditions.** Read `docs/prd/<feature>.md` and `docs/design/<feature>-{hld,lld}.md`.
   If the PRD or design is missing or not **Approved**, STOP and point the user to `/prd` or `/design`.
2. **feature-developer**: implement the slice exactly per the LLD — `feature/<name>/` (or the
   project's equivalent: `ui`, `presentation`, `domain`, `data`), typed navigation,
   loading/error/empty states. Pull in **api-integration / state-data-engineer / ui-ux-engineer /
   platform-integration** as the design calls for.
3. **test-qa**: add the unit/integration tests (and E2E flow if critical-path) named in the LLD test plan.
4. **code-reviewer**: enforce standards. Return APPROVE/BLOCK; if BLOCK, route fixes back and re-run.
5. **requirements-verifier**: produce `docs/verification/<feature>.md` — the AC→evidence traceability
   matrix with an overall CONFORMS / DOES NOT CONFORM verdict. Route any ❌/⚠️ back by AC number and re-run
   until it conforms (or surface the gap to the user with the reason).
6. **Report**: summarize what was built, the code-review verdict, the conformance matrix, and tell the
   user exactly how to run the app to see it (the run command(s) documented in CLAUDE.md).

After you run the app: if something is broken or an instruction wasn't followed, request the change and
the orchestrator loops back to the right stage — a behavior gap → fix + re-verify; a missing requirement
→ amend the PRD (`/prd`) and re-design.
