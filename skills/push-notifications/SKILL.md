---
name: push-notifications
description: Push and local notifications for any app — permission flows, token lifecycle, handling all app states, and deep-linking from notifications. Use when implementing remote/local notifications, handling foreground/background/terminated states, or requesting permissions.
---

# Push Notifications

## Structure

Model a small `NotificationService` interface in your shared/portable layer and implement it per
platform (FCM on Android, APNs on iOS, Web Push in browsers). The rest of the app depends on the
interface, never on the provider SDK.

## Setup essentials

- Request permission through the platform's flow (and only when the product moment justifies it —
  not on first launch).
- Manage the device token lifecycle: send it to your backend from the shared layer; refresh on
  rotation; remove on logout.
- Configure platform prerequisites (capabilities/entitlements, provider keys, notification channels
  where the platform requires them) before posting anything.

## Handle all app states (why: dropped notifications are silent bugs)

- **Foreground**: display via the platform API — don't assume the system shows it.
- **Background/terminated**: handle the cold-start payload so the deep-link intent survives launch.
- **Tap**: deep-link via **validated** args — parse the payload into a typed model and treat it as
  untrusted input (see security).

## Anti-patterns

- Assuming foreground messages display automatically.
- Losing the terminated-state launch payload (dropped deep links).
- Trusting notification payloads without parsing/validation.

## Checklist

- [ ] Permission flow per platform requirement
- [ ] Token synced + refreshed to backend from the shared layer
- [ ] Foreground/background/terminated all handled
- [ ] Tap deep-links with validated payload

## Stack-specific notes

Everything above applies to any stack. Before implementing, check
`tech/<stack>/push-notifications.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/push-notifications.md`) and read it if it exists — it holds the stack's
provider wiring. Add new stack-specific lessons there, not here.
