<div align="center">

# 🛠️ Journeywork

### A Claude Code engineering toolkit

**Drop a full specialist team into any project — any stack, any language.**

A portable set of **agents** · **commands** · **skills** for Claude Code, with a
spec-driven workflow and durable quality gates.

![Stack Agnostic](https://img.shields.io/badge/stack-agnostic-blueviolet?style=flat-square)
![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-blue?style=flat-square)
![Zero Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen?style=flat-square)
![Agents](https://img.shields.io/badge/agents-15-orange?style=flat-square)
![Skills](https://img.shields.io/badge/skills-28-teal?style=flat-square)

[Install](#-install) · [Layout](#-layout) · [Core Workflows](#-core-workflows) · [Which Command When](#-which-command-when) · [Extending](#-extending)

</div>

---

## ✨ What you get

|                                 |                                                                                              |
| ------------------------------- | -------------------------------------------------------------------------------------------- |
| 🤖 **15 specialist agents**     | Orchestrator, architect, developers, QA, security, performance, DevOps — a full team         |
| ⚡ **8 slash commands**         | `/new-app` `/prd` `/design` `/build` `/add-feature` `/audit-app` `/upgrade-deps` `/retro`    |
| 📚 **28 stack-agnostic skills** | Universal engineering principles that hold in any stack                                      |
| 🔧 **Per-stack tech notes**     | Concrete libraries, APIs, and gotchas for KMP, React Native, React, Node, Spring Boot & more |
| 🚦 **Durable quality gates**    | Two human approval gates + automated review and PRD-conformance verification                 |
| 🧠 **Knowledge loop**           | `/retro` banks each session's learnings — the toolkit gets smarter with use                  |

---

## 📦 Install

The installer needs **Python 3.8+** and **zero dependencies**. Works for fresh _and_ existing projects:

```bash
python3 install.py                      # install into ./.claude (run from your project)
python3 install.py /path/to/project     # or point it at a project
python3 install.py ~/.claude            # or install user-wide (every project)
python3 install.py --only agents,skills # subset; components: agents,commands,skills,tech
python3 install.py --stack react-native # only that stack's tech notes; default: auto-detect
                                        # from the project (--stack all forces every stack)
python3 install.py --dry-run            # preview without writing
```

### 🚀 Per-stack quick install

Set `JOURNEYWORK` to wherever this folder lives, then paste a block below
(replace `/path/to/your-project`):

```bash
export JOURNEYWORK=/path/to/journeywork   # folder containing this README and install.py
```

<details>
<summary><b>📱 Kotlin Multiplatform (Compose)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack kotlin-multiplatform
```

</details>

<details>
<summary><b>🤖 Android-native (Kotlin — Compose or XML/Views)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack android-native      # Jetpack Compose
python3 "$JOURNEYWORK/install.py" --stack android-native-xml  # XML / View system
```

</details>

<details>
<summary><b>📱 React Native (Expo or bare)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack react-native
```

</details>

<details>
<summary><b>🌐 React (web)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack react
```

</details>

<details>
<summary><b>🟢 Node.js + Express (MongoDB / Redis / Kafka)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack node-express
```

</details>

<details>
<summary><b>☕ Java + Spring Boot</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack spring-boot
```

</details>

<details>
<summary><b>🐳 Backend + infrastructure (docker, kubernetes, kafka, redis)</b></summary>

Infra folders combine with any app stack:

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py" --stack node-express,docker,kubernetes,kafka,redis
```

</details>

<details>
<summary><b>🎯 All stacks (several stacks, or undecided)</b></summary>

```bash
cd /path/to/your-project
python3 "$JOURNEYWORK/install.py"
```

</details>

<details>
<summary><b>🏠 User-wide (<code>~/.claude</code>, available everywhere)</b></summary>

```bash
python3 "$JOURNEYWORK/install.py" ~/.claude
```

</details>

### 📝 CLAUDE.md — maintained for you

The agents read your project's `CLAUDE.md` **first on every task**, so the installer makes sure it
exists and explains how agents, skills, and tech notes fit together:

| Target state                          | What the installer does                                                                  |
| ------------------------------------- | ---------------------------------------------------------------------------------------- |
| ❌ No `CLAUDE.md`                     | **Creates** one — a fill-in stub plus a **"How agents + skills work here"** section       |
| ✅ `CLAUDE.md` already exists         | **Appends** that section — everything you wrote stays intact                              |
| 🔄 Section already there (markers)    | Refreshes **only** that block; your content above _and_ below it is untouched             |
| ✍️ Hand-written section, no markers   | Left alone and reported — you never end up with two competing sections                    |

The block is fenced by `<!-- journeywork:agents-skills:start -->` / `:end`, which is what makes
re-installs idempotent. The section text lives in
[`templates/CLAUDE.section.md`](templates/CLAUDE.section.md) — edit it there, not in each project.
A user-wide install writes to `~/.claude/CLAUDE.md` instead.

You still fill in the part only you know — the stack + the versions **actually installed**, the exact
build/run/test commands agents should use verbatim, and the project's non-negotiables (the
code-reviewer gate enforces whatever you list). Example for React Native:

```markdown
# MyApp

- Stack: React Native <your installed version>, Expo (EAS), TypeScript
- Run: npx expo start · Test: npx tsc --noEmit && npx eslint . && npx jest
```

### 🔄 Safe updates

Re-run the same command any time to **update**. Updates are safe by default:

- 📋 Tracks installs in `.claude/.toolkit-manifest.json`
- ✅ Updates only files you never touched
- 🛡️ **Skips files with project-local changes** (e.g. knowledge added by `/retro`) — your accumulated project knowledge is never destroyed
- 💪 `--force` overwrites anyway (keeps a `.bak` of each)
- 🗑️ Renamed/removed upstream files are _reported_ as obsolete, never auto-deleted

Manual copying of `agents/`, `commands/`, `skills/`, and `tech/` into `.claude/` still works too.
All paths inside these files are relative to that `.claude` directory.

> 📄 **`CLAUDE.md` is the exception** — it stays at your project root, is co-owned with you, and is
> never tracked in the manifest. Only the marked-off section is maintained, so the safe-update rules
> above can neither block it nor overwrite your edits.

---

## 🗂️ Layout

```
agents/     🤖 15 specialist roles — orchestrator, product-analyst, solution-architect,
               feature-developer, ui-ux-engineer, state-data-engineer, api-integration,
               platform-integration, test-qa, code-reviewer, requirements-verifier,
               security-auditor, performance-engineer, release-devops, maintenance-migrator
commands/   ⚡ /new-app /add-feature /audit-app /upgrade-deps /prd /design /build /retro
skills/     📚 28 stack-agnostic knowledge areas (SKILL.md each) — principles for any stack
tech/       🔧 stack-specific supplements: tech/<stack>/<area>.md — concrete libraries,
               APIs, versions, and gotchas for one technology
templates/  📄 CLAUDE.section.md — the "How agents + skills work here" section the installer
               creates or appends into your project's CLAUDE.md (not copied into .claude/)
```

### How skills and tech folders relate

> **Skill** = the universal rules for an area.
> **Tech file** = how to apply them in _your_ stack.

Every skill teaches the universal rules (e.g. `skills/networking-api/` says _"one typed client,
normalized errors, single-flight refresh"_). The matching `tech/<stack>/<area>.md` says how to do
that in a specific stack (e.g. Ktor plugins for Kotlin Multiplatform). Agents read the skill,
detect the project's stack from `CLAUDE.md` or the manifest, then read the matching tech file
**if it exists**. No tech file? The generic skill still fully applies.

**Available tech folders:**

| Type     | Folder                       | Covers                               |
| -------- | ---------------------------- | ------------------------------------ |
| 📱 App   | `tech/kotlin-multiplatform/` | Compose Multiplatform, Android + iOS |
| 🤖 App   | `tech/android-native/`       | Android-native, Kotlin + Jetpack Compose |
| 🤖 App   | `tech/android-native-xml/`   | Android-native, Kotlin + XML/View system |
| 📱 App   | `tech/react-native/`         | React Native, Expo or bare           |
| 🌐 App   | `tech/react/`                | React for the web                    |
| 🟢 App   | `tech/node-express/`         | Node.js + Express with MongoDB       |
| ☕ App   | `tech/spring-boot/`          | Java + Spring Boot                   |
| 🐳 Infra | `tech/docker/`               | Compose, BuildKit                    |
| ☸️ Infra | `tech/kubernetes/`           | GitOps                               |
| 📨 Infra | `tech/kafka/`                | Broker-side Kafka                    |
| 🔴 Infra | `tech/redis/`                | Server-side Redis                    |

Infra folders combine with any app stack — for kafka/redis, the _clients_ live in the app stacks.
Add more per `tech/README.md`.

> 💡 **Version policy:** tech folders name a version only to state a version-specific fact — they
> never pin a version to use. For an **existing project**, the versions in its manifest/lockfile
> always win. For a **new project**, agents look up the current stable/LTS at setup, prefer LTS,
> and record chosen versions in `CLAUDE.md`. Upgrades are proposed only via `/upgrade-deps`
> (full policy in `tech/README.md`).

---

## 🔁 Core workflows

- 🆕 **New project** — `/new-app <description>`: clarify stack → scaffold → design system → state → API → features → tests → review → release lanes.
- 📋 **Spec-driven feature** — `/prd <requirement>` → _you approve_ → `/design <feature>` → _you approve_ → `/build <feature>` → automated code review + PRD-conformance verification. **The two human gates are never skipped.**
- ⚡ **Quick feature** — `/add-feature <description>`: one coherent vertical slice with tests + review.
- 🔍 **Existing codebase** — `/audit-app` first — _always_ audit before editing. Then `/upgrade-deps` or incremental improvement.
- 🧠 **Knowledge loop** — `/retro` after significant work: distills the session's non-obvious learnings into the right skill, tech file, or `CLAUDE.md`.

### 🌟 Step-by-step: shipping a feature spec-driven

The flagship workflow — **three stages, two human gates, nothing skipped:**

```mermaid
flowchart LR
    A["/prd"] --> B{"👤 You<br/>approve"}
    B --> C["/design"]
    C --> D{"👤 You<br/>approve"}
    D --> E["/build"]
    E --> F["🤖 Auto review +<br/>conformance matrix"]
    F --> G["▶️ You run<br/>the app"]
    G -.->|broken / missing| A
    G -->|"ship it 🎉"| H["/retro"]
```

#### Stage 1 — `/prd user can reset their password` 📋

The **product-analyst** turns your one-liner into `docs/prd/password-reset.md`: numbered, testable
acceptance criteria (AC-1, AC-2, …), non-goals, explicit assumptions. It asks at most 1–2
questions, then **stops**. You read the PRD, edit or comment as needed, and say _"approved"_ —
Claude sets the doc's `Status: Approved`. **Nothing proceeds without this.**

#### Stage 2 — `/design password-reset` 📐

The **solution-architect** (refusing to run if the PRD isn't Approved) produces two docs traced to
the ACs:

- `docs/design/password-reset-hld.md` — components, data flow, risks
- `docs/design/password-reset-lld.md` — file plan, types, signatures, test plan — detailed enough that coding is mechanical

It **stops** again. You review, approve, status flips.

#### Stage 3 — `/build password-reset` 🏗️

No human gate until the end. The **orchestrator** drives:

```
feature-developer  →  implements exactly per the LLD
test-qa            →  adds the tests named in the test plan
code-reviewer      →  APPROVE / BLOCK (blocks route back automatically)
requirements-verifier → docs/verification/password-reset.md — a matrix proving
                        each AC with evidence (test name or file:line) + CONFORMS verdict
```

You get a summary plus the exact command to run the app.

#### Then you run the app ▶️

- 🐛 Something broken → say so; it loops back to the right stage.
- ➕ Missing requirement → `/prd` amends the PRD (new ACs, **never renumbered**) and the cycle repeats from design.
- 🧠 Finish with `/retro` to bank what was learned.

---

## 🧭 Which command when

| Command                       | Use when                                   | Produces                                  | Gate                              |
| ----------------------------- | ------------------------------------------ | ----------------------------------------- | --------------------------------- |
| 🆕 `/new-app <desc>`          | Empty folder, new product                  | Scaffolded, tested, reviewable app        | quality gates per slice           |
| 📋 `/prd <requirement>`       | Feature worth specifying                   | `docs/prd/<feature>.md`                   | 👤 **you approve**                |
| 📐 `/design <feature>`        | PRD approved                               | `docs/design/<feature>-{hld,lld}.md`      | 👤 **you approve**                |
| 🏗️ `/build <feature>`         | Design approved                            | The feature + verification matrix         | 🤖 automated review + conformance |
| ⚡ `/add-feature <desc>`      | Small/obvious change, specs overkill       | One vertical slice + tests + review       | 🤖 code-reviewer                  |
| 🔍 `/audit-app`               | Unfamiliar/legacy codebase — run **FIRST** | `docs/audit.md`, prioritized plan         | 👤 **you approve before edits**   |
| ⬆️ `/upgrade-deps [versions]` | Toolchain/dependency bumps                 | Stepwise verified upgrade                 | ✅ green builds per step          |
| 🧠 `/retro [focus]`           | After significant work                     | Learnings routed to skills/tech/CLAUDE.md | —                                 |

> **Rule of thumb** 👍
> User-visible behavior worth agreeing on before code → the `/prd` path.
> A refactor, a small screen, a fix → `/add-feature`.
> Touching an app you didn't build → `/audit-app` **first**.

---

## 🧩 Extending

- 🆕 **New stack** — create `tech/<stack>/` and add `<area>.md` files matching skill names as you learn stack-specific lessons (see `tech/README.md`).
- 📚 **New knowledge** — goes in **skills** (generic) or **tech files** (stack-specific) — one place, never duplicated across agents. `/retro` automates this routing.
- 🎮 **Project-specific domain rules** (your game engine, your pricing rules) — create a skill in the _project's own_ `.claude/skills/`, not here. `tech/kotlin-multiplatform/game-engine-ludo.md` is a worked example of a good project-level domain skill.

---

<div align="center">

**Journeywork** — install once, ship with a team. 🚢

</div>
