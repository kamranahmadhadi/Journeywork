
# Push Notifications (FCM + APNs via expect/actual)

> **Kotlin Multiplatform (Compose) supplement** to `skills/push-notifications/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

There is no unified KMP push library — model a common `NotificationService` interface in `commonMain`
and back it with `expect`/`actual`:

- **Android** (`androidMain`/`androidApp`): Firebase Cloud Messaging (`firebase-messaging`) — receive messages, manage the token, create channels.
- **iOS** (`iosMain`/`iosApp`): APNs via `UNUserNotificationCenter` — request authorization, register, handle delivery.

## Setup essentials

- iOS: enable the Push capability, configure the APNs key, request authorization, register for remote notifications.
- Android: create notification channels before posting; declare `POST_NOTIFICATIONS` (API 33+) and request it at runtime.
- Send the device token to your backend from the shared layer; refresh on token rotation.

## Handle all app states (why: dropped notifications are silent bugs)

- Foreground: display via the platform API (don't assume the system shows it).
- Background/terminated: handle the cold-start payload to restore deep-link intent.
- Tapping a notification deep-links via **validated** args (parse the payload — treat it as untrusted).

## Anti-patterns

- Assuming foreground messages display automatically.
- Losing the terminated-state launch payload (dropped deep links).
- Trusting notification payloads without parsing/validation.

## Checklist

- [ ] Permission flow (iOS + Android 13+)
- [ ] Token synced + refreshed to backend from the shared layer
- [ ] Foreground/background/terminated all handled
- [ ] Tap deep-links with validated payload
