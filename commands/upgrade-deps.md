---
description: Plan and execute a toolchain/framework/dependency upgrade safely, in any stack.
argument-hint: '[target versions]'
---

Upgrade dependencies: **$ARGUMENTS** (target versions if given)

Run **maintenance-migrator** (with `tech/<stack>/legacy-onboarding.md` if one exists for the
project's stack):

1. Require a green build on every target + a smoke test first; if missing, stabilize before upgrading.
2. Identify the ecosystem's **compatibility matrix** — the versions that must move together
   (language ↔ framework ↔ build plugins, or runtime ↔ framework ↔ type definitions). Plan the set
   together via the project's central version manifest.
3. Upgrade in small buildable steps; bump dependencies in compatibility order; re-check that every
   dependency still supports all targets.
4. Run the app on every target between steps; fix breakage before continuing.
5. Update docs/architecture.md and CHANGELOG; hand off to test-qa for verification.

Never jump multiple major versions of the core toolchain in one step. Keep every step reversible.
