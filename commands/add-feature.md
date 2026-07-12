---
description: Add a complete, production-ready feature slice to the existing app.
argument-hint: '<feature description>'
---

Add this feature: **$ARGUMENTS**

Act as the orchestrator from the main conversation, delegating each step to specialist agents via
the Agent tool. Do not spawn the orchestrator agent itself — subagents cannot delegate further, so
coordination must stay at the top level.

1. Read CLAUDE.md (and docs/architecture.md _if it exists_) to match existing conventions and
   identify the stack; if there's no architecture doc yet, follow CLAUDE.md's stack and layout.
   Specialists read the matching `tech/<stack>/` notes where they exist.
2. **solution-architect** (if structural): confirm where the slice lives + new routes.
3. **feature-developer**: build `feature/<name>/` (or the project's equivalent) — `ui`,
   `presentation` (state holder + immutable state), `domain`, `data`, typed navigation; handle
   loading/error/empty.
4. Pull in **api-integration** / **state-data-engineer** / **ui-ux-engineer** /
   **platform-integration** as the slice needs.
5. **test-qa**: add unit + integration tests (and an E2E flow if it's a critical path).
6. **code-reviewer**: enforce standards; return APPROVE/BLOCK.

Deliver a single coherent slice, not scattered edits.
