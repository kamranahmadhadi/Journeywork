
# CI/CD & Release (Gradle + Fastlane)

> **Kotlin Multiplatform (Compose) supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pipeline shape

- **Android**: `./gradlew :androidApp:bundleRelease` (AAB), signed via a CI-stored keystore; ship with Fastlane `supply`.
- **iOS**: Gradle builds the `Shared` framework; Xcode/`xcodebuild` builds the app; sign via **match**; ship with Fastlane `pilot`/`deliver`.
- **CI** (GitHub Actions/etc.): on PR run `ktlintCheck`, `detekt`, `:shared:allTests`, `:androidApp:assembleDebug`, and `:shared:iosSimulatorArm64Test`; on tag, build + distribute. One reproducible command per outcome; document in `docs/playbooks/release.md`.

## Standards (why: safe, repeatable shipping)

- Versioning: semver, with `versionName`/`versionCode` (Android, via the catalog/Gradle) and `MARKETING_VERSION`/build number (iOS xcconfig) kept in sync.
- Signing material lives in CI secrets / match — never in the app repo.
- Gate release on green tests + code-reviewer approval.
- Maintain a CHANGELOG; tag releases.
- No OTA: a KMP app ships compiled native + framework code — every change goes through the store.

## Anti-patterns

- Manual local builds that "work on my machine" with no documented lane.
- Committing keystores/provisioning profiles.
- Shipping without the QA + review gates.

## Checklist

- [ ] Fastlane lanes for Android + iOS build/beta/release
- [ ] Signing via match / CI secrets
- [ ] CI runs ktlint/detekt/tests/builds on PR
- [ ] Versioned (both platforms in sync), changelog'd, gated release
