# Realtime Sockets (React Native)

> **React Native supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Plain WebSocket**: built into RN (`new WebSocket(url)`) — no library needed. RN 0.86 preserves
  Cookie headers on the handshake.
- **Socket.IO server**: use **socket.io-client** (it works in RN; match the server's major
  version). Remember Socket.IO ≠ raw WebSocket — see the generic skill.
- Wrap the connection in **one module** exposing a typed event stream + `send(intent)`; screens and
  stores never touch the socket object.

## Mobile lifecycle (where RN socket bugs actually live)

- **Backgrounding kills sockets**: iOS suspends the JS runtime seconds after background — the
  socket dies and no JS runs to notice. Don't fight it: on `AppState` → `background`, expect the
  connection gone; on `active`, reconnect and **request a state snapshot** to resync. Never assume
  continuity across a background gap; push notifications are the channel for "something happened
  while you were away".
- **Network switches** (Wi-Fi ↔ cellular) drop connections silently: wire
  `@react-native-community/netinfo` to trigger reconnect attempts with capped exponential backoff
  (+ jitter), instead of waiting for a dead socket to time out.
- Surface connection state (connected / reconnecting / offline) in a store the UI renders.

## Protocol discipline

- zod-parse every incoming event into a typed union before it touches a store; drop + log unknown
  events. Outgoing messages are typed intents.
- Handshake auth with a token read from secure storage; `wss://` always; re-auth on reconnect
  (the old token may have expired mid-session — handle auth-failure-on-reconnect by refreshing).
- Expect duplicates and out-of-order delivery around reconnects; make event application idempotent
  (sequence numbers or last-write-wins per entity).

## Testing

Fake the socket module (scripted event stream + recorded intents) for store/logic tests; test
reconnect, duplicate, out-of-order, and malformed-payload cases explicitly. E2E happy-path with a
dev server via Maestro.

## Anti-patterns

- Socket logic inside components/hooks per screen (reconnect chaos on every navigation).
- Assuming the socket survives backgrounding on iOS.
- Blind event replay after reconnect instead of snapshot resync.
