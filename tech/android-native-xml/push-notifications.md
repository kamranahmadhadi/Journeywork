# Android Push Notifications (FCM)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/push-notifications/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## FCM wiring

Use **Firebase Cloud Messaging** (`com.google.firebase:firebase-messaging`, via the Firebase BOM) with
the `google-services` plugin and `google-services.json`. Subclass **`FirebaseMessagingService`** and
register it in the manifest with a `com.google.firebase.MESSAGING_EVENT` intent filter.

- **`onNewToken(token)`** — fires on install/restore/rotation; **send the token to your backend** and
  reconcile on logout. Never assume the last token is still valid; treat it as server-owned state.
- **`onMessageReceived(msg)`** — your handler for incoming messages (see delivery rules below).

## Channels & the runtime permission (why: no channel = silent drop; no grant = no display)

- **Notification channels are mandatory since Android 8/API 26.** Create channels once (idempotent) at
  startup with `NotificationManager.createNotificationChannel`; a notification posted to a missing
  channel is dropped. Users control importance/sound per channel — pick sensible defaults.
- **`POST_NOTIFICATIONS` is a runtime permission from Android 13/API 33.** Declare it in the manifest
  and **request it** from your Activity/Fragment via the Activity Result API (`RequestPermission`
  contract) — without the grant, posts are silently suppressed. Older OS versions grant it implicitly.

## Data vs notification messages (why: only one guarantees your handler runs)

- **Notification messages** (a `notification` payload) are auto-displayed by the system when the app is
  **backgrounded/killed** — `onMessageReceived` runs **only** when foregrounded. You can't customize
  the tray UI or guarantee your code sees it.
- **Data messages** (data-only payload) always invoke `onMessageReceived` (subject to Doze/priority), so
  **use data messages when you need guaranteed delivery to your handler** and build the notification
  yourself. Set `priority: high` for time-sensitive delivery; keep payloads small.

## Deep-link the tap

Post with `NotificationCompat.Builder`, and attach a **`PendingIntent`** carrying the destination. The
flag is required from Android 12/API 31:

```kotlin
val pi = PendingIntent.getActivity(
    ctx, 0, deepLinkIntent,
    PendingIntent.FLAG_IMMUTABLE or PendingIntent.FLAG_UPDATE_CURRENT,
)
```

Route the extras through your validated deep-link handler (see `security.md`) — never trust them blindly.

## Anti-patterns

- Posting to a channel you never created (Android 8+), so nothing appears and no error surfaces.
- Assuming notifications show on Android 13+ without requesting `POST_NOTIFICATIONS`.
- Relying on notification-message payloads for data you must process — the handler won't run when backgrounded.
- Mutable `PendingIntent`s (omitting `FLAG_IMMUTABLE`) — rejected on Android 12+ and a security hole.
- Persisting the FCM token only locally and never syncing rotations to the backend.

## Checklist

- [ ] `FirebaseMessagingService` registered; `onNewToken` syncs the token to the backend
- [ ] Channels created at startup; `POST_NOTIFICATIONS` requested on Android 13+
- [ ] Data messages used where guaranteed handler delivery matters; payloads small + high priority
- [ ] Tap opens a validated deep link via a `FLAG_IMMUTABLE` `PendingIntent`
