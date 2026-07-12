---
name: requirements-verification
description: How to verify a built feature against its PRD's acceptance criteria and produce a traceability matrix (AC → evidence → verdict). Use as the final conformance gate, distinct from engineering code review and the test suite.
---

# Requirements Verification

Engineering review (code-reviewer) asks "is this good code?" The test suite asks "does it pass?"
Requirements verification asks a third, different question: **"does the built feature satisfy the
approved PRD?"** It closes the loop from requirement back to running behavior.

Output lives at `docs/verification/<feature>.md`.

## How to verify

1. Open the **approved** PRD and list every acceptance criterion (AC-1 … AC-N).
2. For each AC, hunt for concrete evidence it is satisfied — in priority order:
   - an automated test that exercises the behavior (best),
   - the specific code path (`file:line`) that implements it,
   - a documented manual reproduction step (last resort).
3. Assign a verdict per AC:
   - **✅ met** — evidence exists and is convincing.
   - **⚠️ partial / unverified** — implemented but no test proves it, or only some cases covered.
   - **❌ not met** — missing, or behaves differently from the AC.
4. Note anything the code does that **no AC asked for** as out-of-scope/undocumented.
5. Give an overall verdict: **CONFORMS** only if every AC is ✅; otherwise **DOES NOT CONFORM**.

## Traceability matrix template

```markdown
# Verification: <Feature name>

- **Verifies PRD:** docs/prd/<feature>.md
- **Date:** <YYYY-MM-DD>
- **Result:** CONFORMS | DOES NOT CONFORM

| AC   | Criterion (short)         | Status | Evidence                              | Notes                                  |
| ---- | ------------------------- | ------ | ------------------------------------- | -------------------------------------- |
| AC-1 | Tapping Save stores draft | ✅     | `DraftRepositoryTest › persists edit` |                                        |
| AC-2 | Success routes to detail  | ✅     | feature/editor/EditorFlow:42          |                                        |
| AC-3 | Error state on save fail  | ⚠️     | EditorStateHolder:30                  | no test covers the failure path        |
| AC-4 | Empty history state       | ❌     | —                                     | screen renders nothing when list empty |

## Undocumented behavior

- <anything built that no AC requested>

## Failures to route back

- AC-3 → test-qa: add a failure-path test.
- AC-4 → feature-developer: implement empty state per PRD.
```

## Rules

- The **approved PRD text is authoritative** — verify against what it says, not what you assume it meant.
- "Looks correct but untested" is ⚠️, never ✅. Unverified is not met.
- You report; you don't fix. Route each ❌/⚠️ back with its AC number to the owning agent.
