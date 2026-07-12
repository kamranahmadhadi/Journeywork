# Android CI/CD & Release (Kotlin + Jetpack Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/ci-cd-release/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Gradle on CI (why: cold runners are slow and flaky without tuning)

Run `./gradlew --no-daemon` on CI (daemons don't survive an ephemeral runner and can leak state).
Enable a **remote build cache** so runners share task outputs across builds; keep the
configuration cache on. Pin the Gradle wrapper and JDK; cache `~/.gradle` between runs. Fail the
build on lint/detekt rather than warning.

## Signing from CI secrets

Never commit a keystore. Store it **base64-encoded in a CI secret**, decode to a file at build time,
and pass the passwords via env vars into `signingConfigs`. Better: enroll in **Play App Signing** —
Google holds the app signing key and you only manage an **upload key** (rotatable if compromised).

```kotlin
signingConfigs.getByName("release") {
    storeFile = file(System.getenv("KEYSTORE_PATH"))
    storePassword = System.getenv("KEYSTORE_PASSWORD")
    keyAlias = System.getenv("KEY_ALIAS"); keyPassword = System.getenv("KEY_PASSWORD")
}
```

## Build the AAB, version from CI

- Ship the **Android App Bundle**: `./gradlew :app:bundleRelease` produces the `.aab` Play requires —
  **not** `assembleRelease`/APK. Play generates per-device APKs from it.
- Derive **`versionCode` from the CI run number** (monotonic) and **`versionName` from the git tag** —
  read both from env in `defaultConfig`; never hand-edit them per release.
- **Upload the R8 `mapping.txt`** (Play Console or Crashlytics) every release so stack traces deobfuscate.

## Distribution & device testing

- Publish with **Fastlane `supply`** or the **Gradle Play Publisher** plugin to the
  internal → closed → open → production tracks, gated by staged rollout. Promote builds, don't rebuild.
- Send QA builds to testers via **Firebase App Distribution** (out-of-band from Play tracks).
- Run instrumented tests on CI with **Gradle Managed Devices** (`managedDevices { ... }` +
  `./gradlew <device>DebugAndroidTest`) — emulators provisioned by Gradle, no manual AVD/farm wiring.

## Anti-patterns

- Uploading an APK to Play, or building `assembleRelease` when the store expects a bundle.
- Committing the keystore or passwords, or hardcoding a static `versionCode`/`versionName`.
- Skipping the mapping-file upload, then staring at obfuscated production crashes.
- Running the Gradle daemon on CI, or no build cache — every job pays full cold-build cost.

## Checklist

- [ ] CI uses `--no-daemon` + remote build cache; wrapper/JDK pinned
- [ ] Signing via CI secret keystore or Play App Signing upload key — nothing committed
- [ ] `bundleRelease` AAB; `versionCode` from run number, `versionName` from tag; `mapping.txt` uploaded
- [ ] Publish via Fastlane `supply`/Play Publisher to tracks; instrumented tests on Gradle Managed Devices
