# Android Platform Interop (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/platform-interop/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Activity Result APIs (why: `onActivityResult` is deprecated)

Register a launcher with **`registerForActivityResult(contract) { result -> }`** on the Activity or
Fragment, then call `launcher.launch(...)`. Built-in contracts cover the common cases:
**`RequestPermission`** / `RequestMultiplePermissions`, **`GetContent`** / `OpenDocument`,
**`TakePicture`**, `StartActivityForResult`. Assign the launcher to a **field** in `onCreate` / the
initializer — i.e. **before the `STARTED` state**; registering later throws. Never reach for the
deprecated `onActivityResult`/`onRequestPermissionsResult` callbacks.

```kotlin
private val picker =
    registerForActivityResult(ActivityResultContracts.GetContent()) { uri ->
        uri?.let { onImagePicked(it) }
    }
// picker.launch("image/*")  // from a click handler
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

## Adopting Compose inside a Views app

The interop that matters on this stack is the **reverse direction** — bringing Compose into an existing
Views UI incrementally:

- Embed a **`ComposeView`** in an XML layout (or add one in a Fragment), then call `setContent { }`.
- Pick a **`ViewCompositionStrategy`** (`DisposeOnViewTreeLifecycleDestroyed` for Fragment-hosted views)
  so the composition disposes with the view lifecycle instead of leaking.
- Get platform handles the ordinary way — `Context`/`lifecycleOwner` from the Fragment/Activity, not
  composition locals. Never smuggle an Activity/Context into a ViewModel or capture it in a long-lived lambda.

## Anti-patterns

- Overriding `onActivityResult`/`onRequestPermissionsResult` instead of a launcher contract.
- Registering a launcher lazily/late (after `STARTED`) instead of as a field before it — throws.
- Requesting a permission with no rationale and no Settings fallback for permanent denial.
- A foreground service missing its `foregroundServiceType`/typed permission — crashes on Android 14+.
- Abusing a foreground service for deferrable work that `WorkManager` should own.
- Holding a `Context`/`Activity` reference past a view's lifecycle, leaking it across config changes.

## Checklist

- [ ] Activity/permission results go through `registerForActivityResult` contracts, registered as a field before `STARTED`
- [ ] Permission flow handles rationale + permanent-denial Settings fallback
- [ ] Foreground services declare `foregroundServiceType` + typed permission; WorkManager for deferrable work
- [ ] Incremental Compose via `ComposeView.setContent` + a `ViewCompositionStrategy`; `Context`/lifecycle from Fragment/Activity
