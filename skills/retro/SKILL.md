---
name: retro
description: End-of-session knowledge consolidation — distill this session's non-obvious learnings and route each to the right knowledge store (a domain skill, a tech folder, CLAUDE.md, or auto-memory). Run PROACTIVELY, without being asked, after completing any significant piece of work (a finished /build, a long debugging session, a feature slice); also when the user runs /retro or says "save what we learned". Must run inline in the main conversation — it needs the session context, so never delegate it to a subagent.
---

# Retro — the knowledge feedback loop

## Why this exists

Claude starts every session with zero memory of previous sessions except what is written down.
A human engineer becomes the project expert because learnings get *consolidated*, not just
experienced. This skill is that consolidation step: it turns session experience into durable
project expertise, enforcing the rule that knowledge changes go in skills (one place), not
scattered across agents.

## What counts as a learning (the bar)

Save only what is **non-obvious and durable**:

- A decision **and its why** — "we chose X over Y because Z" (the why is the valuable part)
- A gotcha that cost real time — "the release build silently does X unless Y"
- A **correction** — something a skill or CLAUDE.md said that this session proved wrong
- A convention that emerged during the work — "component sizes are expressed as a fraction of the container"
- A dead end worth not repeating — "we tried X for layout alignment; it failed because Y"

Do NOT save:

- Anything the code, tests, or git history already record (structure, past fixes, versions,
  what was implemented). If it's discoverable, writing it down only creates future staleness.
- Session-only context — what we were building today, the current bug's status, TODO lists.
- Narration — "we implemented X" is a story, not knowledge. Save the *rule* the work revealed.
- Speculation or unverified hypotheses. If it wasn't confirmed, it isn't knowledge yet.

## Routing table

| Learning type | Destination |
|---|---|
| Stack-agnostic convention, gotcha, or how-to scoped to one area | The matching skill: `skills/<area>/SKILL.md` — e.g. a flaky-test pattern → `testing`, a token/theming rule → `ui-design-system`, an API error-model rule → `networking-api` |
| Stack-specific library/API gotcha (tied to one language or framework) | The matching tech file: `tech/<stack>/<area>.md` — create the file (or the whole stack folder) if it doesn't exist yet |
| Repo-wide rule that every future session must see immediately | `CLAUDE.md` — sparingly; it loads into every session, so it must stay lean |
| User preference, feedback on how to work together, or cross-session project status not derivable from the repo | Auto-memory (Claude's per-project memory directory) — follow its own frontmatter/index format |
| None of the above | Don't save it — and say so in the report, with the reason |

If no existing skill fits and the learning is substantial, create a new skill folder — but
prefer extending an existing skill. Skill sprawl is its own staleness problem.

## Procedure

1. **Harvest.** Re-read the session, and check `git log` / the branch diff if work was
   committed. List every candidate learning. If the user passed a focus argument, weight
   toward that work but don't ignore incidental discoveries.
2. **Filter** each candidate against the bar above. Be ruthless — a short, true knowledge
   base beats a long, stale one. Expect most sessions to yield 0–3 real learnings.
3. **Route and merge.** For each accepted learning, open the destination file and:
   - Already covered → skip, or sharpen the existing wording if this session added precision.
   - Contradicts what's written → **fix the stale text in place**. Deleting wrong knowledge
     is as valuable as adding new knowledge.
   - New → merge it into the section where a future reader would look for it, never a bare
     append at the bottom. Match the file's voice: opinionated, concrete, with the why.
4. **Staleness sweep.** If the session exposed any skill/CLAUDE.md statement as outdated —
   even unrelated to the main work — correct it now, while the evidence is fresh.
5. **Report.** End with a short table: each learning → where it was saved, or "skipped —
   reason". If nothing met the bar, say exactly that; an empty retro is a valid outcome,
   not a failure.
