---
description: Audit an existing codebase before making any changes, in any stack.
argument-hint: '[path or focus areas]'
---

Audit this existing app (do NOT edit code yet): **$ARGUMENTS**

Run **maintenance-migrator** using the legacy-onboarding skill (plus the matching
`tech/<stack>/legacy-onboarding.md` if one exists for the project's stack):

1. Inventory language/framework/build-tool versions, target list, and dependency compatibility + risk.
2. Assess architecture: portable vs platform-specific split, boundaries, business logic in the view
   layer, dead code, test coverage.
3. Check configuration (signing/credentials, permissions, environments, custom platform code) and
   whether every target builds and runs.
4. Write findings to **docs/audit.md** with severity + recommended sequence of improvements.

End with a prioritized plan. Wait for the user to approve before any code changes.
