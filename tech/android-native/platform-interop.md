# Android Platform Interop (Kotlin + Jetpack Compose)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/platform-interop/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Activity Result APIs (why: `onActivityResult` is deprecated and Compose has no Activity override)

From a composable use **`rememberLauncherForActivityResult`** with a typed contract, then call
`launcher.launch(...)`. Built-in contracts cover the common cases: **`RequestPermission`** /
`RequestMultiplePermissions`, **`GetContent`** / `OpenDocument`, **`TakePicture`**, `StartActivityForResult`.
Never reach for the deprecated `onActivityResult`/`onRequestPermissionsResult` callbacks.

```kotlin
val picker = rememberLauncherForActivityResult(ActivityResultContracts.GetContent()) { uri ->
    uri?.let { onImagePicked(it) }
}
// picker.launch("image/*")
```

## Runtime permission flow

1. `ContextCompat.checkSelfPermission` — already granted? proceed.
2. Otherwise launch the `RequestPermission` contract.
3. If `shouldShowRequestPermissionRationale`, show an in-context explanation, then re-request.
4. On permanent denial, **route the user to app Settings** (`ACTION_APPLICATION_DETAILS_SETTINGS`) —
   the system dialog won't reappear. Handle the denied path in your UI state; never assume a grant.

## Foreground services (why: type + permission enforced from Android 14/API 34)

A user-visible ongoing task (location, media playback, data sync) runs in a foreground service. Declare
a **`foregroundServiceType`** on the `<service>` and the **matching typed permission**
(e.g. `FOREGROUND_SERVICE_LOCATION`), then call `startForeground` with the same type. Android 14/API 34
enforces this — a mismatch throws. Post the required ongoing notification. For **deferrable or guaranteed
background work, use `WorkManager`** instead — it survives process death and respects Doze/background
limits; foreground services are for *now, user-visible* work only.

## Compose ↔ View interop

- **`AndroidView { ... }`** hosts a legacy `View` inside Compose (MapView, WebView, a custom View, an
  AdView). Use the `factory`/`update` lambdas; keep mutable state hoisted.
- **`ComposeView`** embeds Compose inside a View/XML hierarchy — the migration bridge for existing apps.
- Get platform handles via composition locals: **`LocalContext.current`**, **`LocalLifecycleOwner.current`**,
  `LocalConfiguration`. Never smuggle an Activity/Context into a ViewModel or capture it in a long-lived lambda.

## Anti-patterns

- Overriding `onActivityResult`/`onRequestPermissionsResult` in a Compose app instead of a launcher contract.
- Requesting a permission with no rationale and no Settings fallback for permanent denial.
- A foreground service missing its `foregroundServiceType`/typed permission — crashes on Android 14+.
- Abusing a foreground service for deferrable work that `WorkManager` should own.
- Holding a `Context`/`Activity` reference past composition, leaking it across config changes.

## Checklist

- [ ] Activity/permission results go through `rememberLauncherForActivityResult` contracts
- [ ] Permission flow handles rationale + permanent-denial Settings fallback
- [ ] Foreground services declare `foregroundServiceType` + typed permission; WorkManager for deferrable work
- [ ] View interop via `AndroidView`/`ComposeView`; `Context`/lifecycle from composition locals
