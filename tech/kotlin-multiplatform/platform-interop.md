
# Platform Interop (expect/actual + cinterop)

> **Kotlin Multiplatform (Compose) supplement** to `skills/platform-interop/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## When to go platform-specific

Only when a capability isn't in `commonMain` or a KMP library: hardware access, platform SDKs,
OS services. Prefer a maintained multiplatform library before writing platform code yourself.

## Preferred pattern: interface in commonMain + DI (Koin); `expect`/`actual` for the rest

Per the official guidance, **rely on standard language constructs first**: declare an `interface` in
`commonMain`, implement it per platform in `androidMain`/`iosMain`, and wire the implementation in with
**Koin** (a platform Koin module). It's testable (swap a fake), allows multiple implementations, and
matches the official Ktor+SQLDelight sample (an `interface DatabaseDriverFactory` provided via DI — not
an `expect class`).

- Use **`expect`/`actual`** for the narrow cases it fits: a top-level **factory function**
  (`expect fun createX(): X`), a property, or subclassing an existing platform type. **Avoid
  `expect`/`actual` classes** for ordinary platform abstractions — they're Beta and lock you to one
  implementation per target (interface + DI is better).
- Keep the common surface small and typed; do platform work behind it and return plain, common types.
- Verify any dependency supports KMP **and** the iOS target before adding it — most AndroidX libraries
  are Android-only and cannot live in `commonMain` (search klibs.io). Android-only deps go in `androidMain`.

## iOS specifics

- **Framework integration**: the local shared module integrates into Xcode via **direct integration** — the Gradle `embedAndSignAppleFrameworkForXcode` build phase (the wizard's and this project's default, best for a mono-repo). SwiftPM-local or CocoaPods-local are alternatives; an **XCFramework** (via SwiftPM/CocoaPods) is for distributing the shared module as a remote package.
- **Adding iOS deps**: Apple SDK frameworks (Foundation, etc.) are available out of the box. For pods, use the **Kotlin CocoaPods Gradle plugin** (`pod("Name")`); for non-pod C/ObjC SDKs use **cinterop** with a `.def` file (the Kotlin/Native compiler generates bindings used from `iosMain`). **Pure-Swift libraries are not supported** — only APIs exported to Objective-C (`@objc`).
- **Exposing Kotlin to Swift**: the public API crosses the `Shared` framework's Objective-C interop. Keep it Swift-friendly — avoid Kotlin-only shapes (sealed hierarchies, generics, default args) at the boundary, and bridge `suspend`/`Flow` with **SKIE** or **KMP-NativeCoroutines** (raw `suspend` → completion handler; `Flow` needs a wrapper).
- **Embedding native UI**: you can't write SwiftUI/UIKit in Kotlin — embed Compose in native via an intermediate `UIViewController`, or drop native views into Compose with `UIKitView`/`UIKitViewController` (`factory`/`update`/`onResize`). **Gotcha:** add `CADisableMinimumFrameDurationOnPhone = true` to `Info.plist` or Compose crashes on high-refresh (ProMotion) devices; add usage-description strings (e.g. `NSCameraUsageDescription`) for any capability used.

## Configuration

- Permissions: declare in `AndroidManifest.xml` and `Info.plist` (with usage-description strings); request at runtime where required (via `expect`/`actual`).
- Keep iOS and Android at feature parity; clearly mark platform-only behavior.

## Anti-patterns

- Writing platform code when a maintained KMP library exists.
- Adding an Android-only dependency to `commonMain` (won't compile for iOS).
- Exposing Kotlin-only types or unbridged `suspend`/`Flow` across the framework boundary.
- Missing iOS usage-description strings (App Store rejection).

## Checklist

- [ ] Maintained KMP library considered first
- [ ] Platform behavior behind an `expect`/`actual` pair
- [ ] iOS SDKs via cinterop; suspend/Flow bridged for Swift
- [ ] Permissions declared + usage strings present; both platforms build; parity documented
