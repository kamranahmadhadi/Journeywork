# Push Notifications (React, web — Web Push)

> **React (web) supplement** to `skills/push-notifications/SKILL.md`. Read the generic skill
> first. Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

Web Push is a **service worker** feature — no vendor SDK required:

- **Subscribe**: `registration.pushManager.subscribe({ userVisibleOnly: true, applicationServerKey })`
  with your **VAPID** public key; send the resulting subscription object to your backend.
- **Send**: backend pushes via the `web-push` library (or your notification provider) to the
  subscription's endpoint.
- **Receive/display**: the service worker's `push` event calls `self.registration.showNotification()`;
  `notificationclick` focuses/opens the right URL (`clients.openWindow`).
- iOS/Safari reality: supported, but on iOS only for **installed (home-screen) PWAs** — Web Push
  is not a reliable reach channel for iOS Safari tab users; plan product expectations accordingly.

## Permission flow (the make-or-break part)

- **Never prompt on page load.** Browsers punish it (Chrome/Firefox suppress or auto-deny origins
  with bad grant rates), and a denied permission is near-unrecoverable — the user must dig into
  site settings. Use a **pre-prompt**: your own UI explaining the value, and only call the real
  permission API after the user opts in there.
- Check `Notification.permission` first; `denied` means don't ask — offer an in-app inbox instead.

## Lifecycle & hygiene

- Subscriptions die silently (user clears data, browser rotates the endpoint): handle
  `pushsubscriptionchange` in the SW, re-sync on app load, and prune subscriptions your backend
  gets `410 Gone` for.
- zod-parse the push payload in the SW before acting on it; deep-link URLs from payloads are
  untrusted input — validate they're same-origin/allowed before `openWindow`.
- Payloads are encrypted in transit by the protocol, but keep them minimal — an id to fetch
  details, not the sensitive details themselves.

## Anti-patterns

- Permission prompt on first paint (burns the channel permanently for a large fraction of users).
- Assuming a stored subscription still works without `410` pruning.
- Building critical product flows on iOS-Safari Web Push reach.
