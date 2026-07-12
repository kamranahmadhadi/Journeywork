# Push Notifications (React Native)

> **React Native supplement** to `skills/push-notifications/SKILL.md`. Read the generic skill
> first. Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Expo**: **expo-notifications** — permissions, Expo push tokens (or raw device tokens), local
  scheduling, categories. Simplest path if you can use Expo's push service.
- **Bare / advanced display needs**: **@react-native-firebase/messaging** (FCM + APNs transport)
  paired with **Notifee** (rich display: channels, actions, foreground presentation, badges).
- Either way, hide it behind your `NotificationService` interface (per the generic skill) so
  screens never import the provider SDK.

## Setup essentials

- **iOS**: Push capability + APNs key uploaded to your provider; request authorization at a
  meaningful product moment, not first launch (you get one prompt).
- **Android 13+**: `POST_NOTIFICATIONS` is a runtime permission — request it explicitly; create
  channels before posting (importance is fixed at channel creation and can't be raised later).
- Token lifecycle: send to backend on obtain, resend on rotation (`onTokenRefresh`), delete on
  logout.

## Handle all app states

- **Foreground**: nothing displays by default — decide and implement explicitly
  (`setNotificationHandler` in expo-notifications / Notifee `displayNotification` on FCM
  `onMessage`).
- **Background**: data-only messages have platform limits (Android Doze, iOS background fetch
  budgets) — don't build features that require guaranteed silent delivery.
- **Terminated/cold start**: read the launching notification (`getLastNotificationResponse` /
  `getInitialNotification`) and route — this is the most commonly dropped path. Navigation may not
  be mounted yet: buffer the intent and navigate once the root navigator is ready.
- **Tap → deep link**: zod-parse the payload (untrusted input) before navigating.

## Testing

Real devices only for the full loop (simulators don't receive APNs; iOS Simulator `.apns` drag-drop
covers display-layer tests only). Test all three app states per platform before shipping.

## Anti-patterns

- Requesting notification permission on first launch with no context.
- Assuming foreground messages display themselves.
- Navigation fired from a cold-start notification before the navigator exists (silently dropped).
