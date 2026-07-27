## How agents + skills work here

<!-- Managed by Journeywork's install.py. Anything you write between the markers around this
     section is replaced on the next install — put project-specific rules outside them. -->

- **Agents** (`.claude/agents/`) are roles. They are thin: they decide _what_ and route work.
- **Skills** (`.claude/skills/`) hold the _how_ — the stack-agnostic principles for one area
  (state, networking, testing, accessibility, …).
- **Tech notes** (`.claude/tech/<stack>/<area>.md`) supplement the matching skill with the concrete
  libraries, APIs, and gotchas of one technology. Read the skill first, then the tech note for this
  project's stack **if it exists** — a missing tech note is normal, the skill fully applies alone.
- An agent MUST read every skill listed in its "Reads first" section before producing code.
- Knowledge changes go in the skill or tech note (one place), never scattered across agents.
- **Version policy:** the versions installed in this project (manifest/lockfile) always win over
  any version named in a tech note. Version gaps are reported as findings and bumped only via
  `/upgrade-deps` — never slipped into feature work.
- **Knowledge feedback loop:** after completing any significant piece of work (a finished `/build`,
  a long debugging session, a feature slice), run the **retro** skill
  (`.claude/skills/retro/SKILL.md`) proactively — do not wait to be asked. It distills the session's
  non-obvious learnings — decisions + why, gotchas, corrections, dead ends — into the matching
  skill, the stack's tech note, this file (sparingly — it loads into every session), or memory, and
  fixes stale knowledge on sight. Never store what the code or git history already records. You can
  also trigger it anytime with `/retro`.

### Entry workflows

- **New project:** `/new-app <description>` — clarify stack → scaffold → design system → state →
  API → features → tests → review → release lanes.
- **Existing codebase:** `/audit-app` FIRST (an audit report lands in `docs/audit.md`) — never edit
  an existing codebase before the audit completes. Then `/upgrade-deps` or incremental work.
- **Spec-driven feature:** `/prd <requirement>` → **you approve** `docs/prd/<feature>.md` →
  `/design <feature>` → **you approve** `docs/design/<feature>-hld.md` + `-lld.md` →
  `/build <feature>` → two automated gates: code-reviewer (standards) and requirements-verifier
  (`docs/verification/<feature>.md`, an AC→evidence matrix). A design is never written against an
  unapproved PRD, nor code against an unapproved design. The two human gates are never skipped.
- **Quick feature:** `/add-feature <description>` — one coherent vertical slice with tests + review.
