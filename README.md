# Journeywork a Claude Code engineering toolkit

A portable, stack-agnostic set of **agents**, **commands**, and **skills** for Claude Code. Drop it
into any project — web, mobile, backend, desktop, any language — and get a full specialist team
with a spec-driven workflow and durable quality gates.

## Install

Use the installer (Python 3.8+, no dependencies) — it works for a fresh project or an existing one:

```bash
python3 install.py                      # install into ./.claude (run from your project)
python3 install.py /path/to/project     # or point it at a project
python3 install.py ~/.claude            # or install user-wide (available in every project)
python3 install.py --only agents,skills # subset; components: agents,commands,skills,tech
python3 install.py --stack react-native # only that stack's tech notes (kotlin-multiplatform,
                                        # react-native, react); default: all stacks
python3 install.py --dry-run            # preview without writing
```

### Per-stack quick install (copy & paste)

Set `JOURNEYWORK` to wherever the Journeywork folder lives on your machine, then paste any block below.
Replace `/path/to/your-project` with your project directory.

```bash
export JOURNEYWORK=/path/to/journeywork   # the folder containing this README and install.py
```

**Kotlin Multiplatform (Compose) project:**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack kotlin-multiplatform
```

**React Native project (Expo or bare):**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack react-native
```

**React (web) project:**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack react
```

**Node.js + Express backend (MongoDB / Redis / Kafka):**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack node-express
```

**Java + Spring Boot backend:**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack spring-boot
```

**Backend + infrastructure (infra folders — docker, kubernetes, kafka, redis — combine with any app stack):**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack node-express,docker,kubernetes,kafka,redis
```

**All stacks (project uses several, or you're undecided):**

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py"
```

**User-wide (into `~/.claude`, available in every project):**

```bash
python3 "$JOURNEYWORK/install.py" ~/.claude
```

### CLAUDE.md

The agents read the project's `CLAUDE.md` first on every task, so the installer maintains it for you:

- **No `CLAUDE.md`** → it creates one: a fill-in stub plus a **"How agents + skills work here"**
  section explaining how agents, skills, and tech notes relate.
- **`CLAUDE.md` already exists** → it **appends** that section, leaving everything you wrote intact.
- The section is wrapped in `<!-- journeywork:agents-skills:start/end -->` markers, so a later
  install refreshes just that block — your own content, inside or outside the file, is never
  rewritten. A hand-written section under the same heading (no markers) is left alone and reported.

The section text lives in [`templates/CLAUDE.section.md`](templates/CLAUDE.section.md) — edit it
there. A user-wide install writes to `~/.claude/CLAUDE.md` instead.

You still fill in the part only you know — the stack + installed versions, the exact
build/run/test commands, and the project's non-negotiables (the code-reviewer gate enforces
whatever you list). E.g. for React Native:

```markdown
# MyApp
- Stack: React Native <your installed version>, Expo (EAS), TypeScript
- Run: npx expo start · Test: npx tsc --noEmit && npx eslint . && npx jest
```

Re-run the same command any time to **update**. Updates are safe by default: the installer tracks
what it installed in `.claude/.toolkit-manifest.json`, updates only files you never touched, and
**skips files with project-local changes** (e.g. knowledge added by `/retro`) so accumulated
project knowledge is never destroyed — use `--force` to overwrite those anyway (a `.bak` copy of
each is kept). Files it renamed/removed upstream are reported as obsolete, never auto-deleted.
Manual copying of `agents/`, `commands/`, `skills/`, and `tech/` into `.claude/` still works too.

All paths inside these files (`skills/...`, `tech/...`) are relative to that `.claude` directory.
`CLAUDE.md` is the exception — it stays at the project root, is co-owned with you, and is never
tracked in the manifest; only the marked-off section is maintained.

## Layout

```
agents/     15 specialist roles (orchestrator, product-analyst, solution-architect,
            feature-developer, ui-ux-engineer, state-data-engineer, api-integration,
            platform-integration, test-qa, code-reviewer, requirements-verifier,
            security-auditor, performance-engineer, release-devops, maintenance-migrator)
commands/   /new-app /add-feature /audit-app /upgrade-deps /prd /design /build /retro
skills/     28 stack-agnostic knowledge areas (SKILL.md each) — principles that hold in any stack
tech/       stack-specific supplements: tech/<stack>/<area>.md with the concrete libraries,
            APIs, versions, and gotchas for one technology
templates/  CLAUDE.section.md — the "How agents + skills work here" section the installer
            creates or appends into the project's own CLAUDE.md (not copied into .claude/)
```

**How skills and tech folders relate:** every skill teaches the universal rules for its area
(e.g. `skills/networking-api/` says "one typed client, normalized errors, single-flight refresh").
The matching `tech/<stack>/<area>.md` says how to do that in a specific stack (e.g. Ktor plugins for
Kotlin Multiplatform). Agents read the skill, detect the project's stack from CLAUDE.md or the
manifest, then read the matching tech file **if it exists**. No tech file? The generic skill still
fully applies.

Currently available tech folders — app stacks: `tech/kotlin-multiplatform/` (Compose
Multiplatform, Android + iOS), `tech/react-native/` (React Native, Expo or bare),
`tech/react/` (React for the web), `tech/node-express/` (Node.js + Express with
MongoDB), `tech/spring-boot/` (Java + Spring Boot); infrastructure
(combine with an app stack): `tech/docker/` (Compose, BuildKit), `tech/kubernetes/`
(GitOps), `tech/kafka/` (broker-side Kafka), and `tech/redis/` (server-side Redis) —
for kafka/redis the clients live in the app stacks. Add more per `tech/README.md`.

Tech folders name a version only to state a version-specific fact — they never pin a version to
use. For an **existing project**, the versions in its manifest/lockfile always win; for a **new
project**, agents look up the current stable/LTS at setup (web search / the ecosystem's release
page), prefer LTS, and record the chosen versions in CLAUDE.md. Upgrades are proposed only via
`/upgrade-deps` (full policy in `tech/README.md`).

## Core workflows

- **New project**: `/new-app <description>` — clarify stack → scaffold → design system → state →
  API → features → tests → review → release lanes.
- **Spec-driven feature**: `/prd <requirement>` → *you approve* → `/design <feature>` → *you
  approve* → `/build <feature>` → automated code review + PRD-conformance verification. The two
  human gates are never skipped.
- **Quick feature**: `/add-feature <description>` — one coherent vertical slice with tests + review.
- **Existing codebase**: `/audit-app` first — always audit before editing. Then `/upgrade-deps` or
  incremental improvement.
- **Knowledge loop**: `/retro` after significant work — distills the session's non-obvious learnings
  into the right skill, tech file, or CLAUDE.md so Journeywork gets smarter with use.

### Step-by-step: shipping a feature spec-driven

The flagship workflow. Three stages, two human gates, nothing skipped:

**Stage 1 — `/prd user can reset their password`**
The product-analyst turns your one-liner into `docs/prd/password-reset.md`: numbered, testable
acceptance criteria (AC-1, AC-2, …), non-goals, explicit assumptions. It asks at most 1–2 questions,
then **stops**. You read the PRD, edit or comment as needed, and say "approved" — Claude sets the
doc's `Status: Approved`. Nothing proceeds without this.

**Stage 2 — `/design password-reset`**
The solution-architect (refusing to run if the PRD isn't Approved) produces two docs traced to the
ACs: `docs/design/password-reset-hld.md` (components, data flow, risks) and `-lld.md` (file plan,
types, signatures, test plan — detailed enough that coding is mechanical). It **stops** again. You
review, approve, status flips.

**Stage 3 — `/build password-reset`**
No human gate until the end. The orchestrator drives: feature-developer implements exactly per the
LLD → test-qa adds the tests named in the test plan → code-reviewer returns APPROVE/BLOCK (blocks
route back automatically) → requirements-verifier produces `docs/verification/password-reset.md`,
a matrix proving each AC with evidence (test name or file:line) and a CONFORMS verdict. You get a
summary plus the exact command to run the app.

**Then you run the app.** Something broken → say so; it loops back to the right stage. Missing
requirement → `/prd` amends the PRD (new ACs, never renumbered) and the cycle repeats from design.
Finish with `/retro` to bank what was learned.

### Which command when

| Command | Use when | Produces | Gate |
|---|---|---|---|
| `/new-app <desc>` | Empty folder, new product | Scaffolded, tested, reviewable app | quality gates per slice |
| `/prd <requirement>` | Feature worth specifying | `docs/prd/<feature>.md` | **you approve** |
| `/design <feature>` | PRD approved | `docs/design/<feature>-{hld,lld}.md` | **you approve** |
| `/build <feature>` | Design approved | The feature + verification matrix | automated review + conformance |
| `/add-feature <desc>` | Small/obvious change, specs overkill | One vertical slice + tests + review | code-reviewer |
| `/audit-app` | Unfamiliar/legacy codebase — run FIRST | `docs/audit.md`, prioritized plan | **you approve before edits** |
| `/upgrade-deps [versions]` | Toolchain/dependency bumps | Stepwise verified upgrade | green builds per step |
| `/retro [focus]` | After significant work | Learnings routed to skills/tech/CLAUDE.md | — |

Rule of thumb: user-visible behavior worth agreeing on before code → the `/prd` path; a refactor,
a small screen, a fix → `/add-feature`; touching an app you didn't build → `/audit-app` first.

## Extending

- **New stack**: create `tech/<stack>/` and add `<area>.md` files matching skill names as you learn
  stack-specific lessons (see `tech/README.md`).
- **New knowledge**: goes in skills (generic) or tech files (stack-specific) — one place, never
  duplicated across agents. `/retro` automates this routing.
- **Project-specific domain rules** (your game engine, your pricing rules): create a skill in the
  *project's own* `.claude/skills/`, not here. `tech/kotlin-multiplatform/game-engine-ludo.md` is a
  worked example of what a good project-level domain skill looks like.
