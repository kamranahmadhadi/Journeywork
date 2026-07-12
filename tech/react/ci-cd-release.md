# CI/CD & Release (React, web)

> **React (web) supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pipeline shape

- **On PR**: `tsc --noEmit`, ESLint, Vitest, a **production build** (build failures are the #1
  thing unit tests miss), Playwright E2E on critical paths, and a bundle-size budget check
  (size-limit) — the same commands developers run locally.
- **Preview deployments per PR** (Vercel/Netlify/Cloudflare or your own) — reviewers click the
  thing instead of imagining it; E2E can target the preview URL.
- **On main/tag**: build once, deploy that artifact through environments (staging → production) —
  never rebuild per environment; environment differences come from runtime config.

## Web-specific release mechanics

- **No store gate — deploys are instant, and so are regressions.** Compensate with staged
  rollout/feature flags for risky changes and a one-click rollback (previous immutable deploy
  kept warm).
- **Caching is the versioning system**: hashed asset filenames get `Cache-Control: immutable`;
  `index.html` (and the RSC/SSR entry) gets no-cache. Getting this backwards is the classic
  "users stuck on the old app for a week" bug.
- **Stale-chunk handling**: users with an open tab from the previous deploy will lazy-load chunks
  that no longer exist — handle dynamic-import failure with a reload prompt (and keep old assets
  servable for a grace period).
- Upload **source maps** to your error tracker (Sentry et al.) per release, keyed by a release id;
  don't serve them publicly unless that's a deliberate choice.

## Versioning

Semver + git tags; a `release` id (commit SHA) injected at build for error-tracker correlation and
a visible build stamp. Changelog per release.

## Anti-patterns

- Deploying whatever the branch builds per environment instead of promoting one artifact.
- `Cache-Control` defaults left to the host (usually wrong in one direction or the other).
- Shipping Friday-afternoon deploys with no rollback story or error-rate watch.
- CI green without ever running a production build.
