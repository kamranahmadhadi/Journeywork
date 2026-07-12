---
name: ci-cd-release
description: Builds, signing, CI/CD, and release/distribution for any app. Use when setting up pipelines, cutting releases, managing signing/credentials, versioning, or submitting/deploying. Consult for any build or release task.
---

# CI/CD & Release

## Pipeline shape

- **On PR**: run the same verification command developers run locally — lint, format check, tests,
  and a build for every supported target. One command per outcome, reproducible on any machine.
- **On tag/main**: build the release artifact(s), sign with credentials from CI secrets, and
  distribute (store track, TestFlight, registry, deploy target — per project).
- Use the ecosystem's release automation (Fastlane for mobile, the platform CLI, or plain CI jobs);
  document every lane/step in `docs/playbooks/release.md`.

## Standards (why: safe, repeatable shipping)

- **Versioning**: semver plus the platform's build number, kept in sync across all targets from one
  source of truth.
- **Signing/credentials** live in CI secrets or a signing service — never in the repo.
- **Gate releases** on green tests + code review; never ship around a failed gate.
- Maintain a CHANGELOG; tag releases.
- Know your update channel: store-reviewed binaries, server deploys, or OTA updates — and what each
  means for rollback.

## Anti-patterns

- Manual local builds that "work on my machine" with no documented lane.
- Committing keystores/certificates/provisioning material.
- Shipping without the QA + review gates.
- CI running a different check set than local (drift means surprises).

## Checklist

- [ ] Reproducible lanes for build/beta/release per target
- [ ] Signing via CI secrets, nothing in the repo
- [ ] CI runs the same verification command as local on every PR
- [ ] Versioned (all targets in sync), changelog'd, gated release

## Stack-specific notes

Everything above applies to any stack. Before pipeline work, check `tech/<stack>/ci-cd-release.md`
in this same `.claude` directory (e.g. `tech/kotlin-multiplatform/ci-cd-release.md`) and read it if
it exists — it holds the stack's build commands and signing mechanics. Add new stack-specific
lessons there, not here.
