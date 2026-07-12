---
description: Scaffold and build a new app from scratch to production standards, in any stack.
argument-hint: '<app description — include the stack if you have a preference>'
---

Build a new app for: **$ARGUMENTS**

Act as the orchestrator from the main conversation. Follow this flow, delegating each step to
specialist agents via the Agent tool — do not spawn the orchestrator agent itself (subagents cannot
delegate further; coordination must stay at the top level):

1. **Clarify** (only if blocked): stack/platforms if not stated, key features, backend, auth method.
   If a `tech/<stack>/` folder exists for the chosen stack, specialists must read its notes.
2. **solution-architect**: confirm the stack, then **verify the current stable/LTS versions of its
   core pieces via web search** (never assume a tech-file baseline is still current) and record
   stack + versions in CLAUDE.md with build/run/test commands. Scaffold with the ecosystem's
   official generator, set up the app shell + navigation skeleton, DI, the version manifest, and
   linter/formatter. Record decisions in docs/architecture.md.
3. **ui-ux-engineer**: theme tokens + core component primitives + dark mode.
4. **state-data-engineer**: state holders, persistence (key-value/database/secure storage).
5. **api-integration**: typed network client, error model, auth lifecycle (only if the app needs a backend).
6. **feature-developer**: build each feature as a vertical slice with loading/error/empty states.
7. **platform-integration**: any required permissions/platform-specific code; ensure every target builds.
8. **test-qa** + **code-reviewer**: tests green on all targets, standards pass (mandatory gate).
9. **release-devops**: release lanes + CI skeleton.

Report progress against a TodoWrite plan. Keep slices small and shippable.
