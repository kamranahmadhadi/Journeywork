---
description: Distill this session's non-obvious learnings into skills / tech notes / CLAUDE.md / memory so project knowledge grows over time.
argument-hint: '[optional focus, e.g. "the animation work"]'
---

Run a knowledge retro for this session. Focus (optional): **$ARGUMENTS**

Read and follow the **retro** skill (`skills/retro/SKILL.md`) exactly:

1. Harvest candidate learnings from this conversation and the branch's recent commits.
2. Filter to non-obvious + durable only (decisions with their why, gotchas, corrections,
   emergent conventions, dead ends). Drop anything the code or git history already records.
3. Route each learning to the right store — the matching `skills/<area>/SKILL.md`, the matching
   `tech/<stack>/<area>.md` for stack-specific gotchas, CLAUDE.md (sparingly), or auto-memory —
   merging into existing text, never blind-appending.
4. Fix any stale knowledge this session exposed, even if unrelated to the main work.
5. End with the saved/skipped report.

Do this inline in the current conversation — do NOT delegate to a subagent; a subagent
cannot see this session and would have nothing to harvest.
