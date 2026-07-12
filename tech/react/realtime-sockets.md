# Realtime Sockets (React, web)

> **React (web) supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Server-push only** (notifications, live feed, job progress): **SSE** (`EventSource`) — simpler
  than WebSocket, auto-reconnects natively, plain HTTP (proxies/load balancers just work).
  Don't reach for WebSocket when SSE suffices.
- **Bidirectional** (chat, collaboration, multiplayer): native **WebSocket**, or **socket.io-client**
  when the server is Socket.IO (protocol mismatch rule per the generic skill — match majors).
- Wrap the connection in **one module** exposing a typed event stream + `send(intent)`; expose
  connection state through your store. Components subscribe to the store — a `useEffect` opening a
  socket per component is reconnect chaos.

## Browser lifecycle (where web socket bugs live)

- **Background tabs get throttled** (timers clamped, not JS-suspended like mobile) — heartbeats may
  slow and servers may drop you. Wire `visibilitychange`: on visible, verify liveness and resync;
  don't assume the quiet socket is alive.
- **bfcache**: back/forward restores the page with the socket dead — reconnect on `pageshow` with
  `event.persisted`.
- **Multi-tab**: N tabs = N connections by default. If that's costly, one `SharedWorker` owns the
  socket and fans out via ports/`BroadcastChannel`.
- Reconnect with capped exponential backoff + jitter on `close`/`error` and on `navigator.onLine`
  regaining; then **snapshot resync**, never blind replay (generic skill rule).

## Auth & protocol

- The browser `WebSocket` API can't set headers — authenticate via the session **cookie** on the
  handshake (same-origin/BFF; check `Origin` server-side), or a short-lived one-time ticket in the
  URL (never a long-lived bearer token in a URL — it lands in logs).
- zod-parse every incoming event into a typed union; version the protocol; idempotent application
  around reconnects.

## Anti-patterns

- WebSocket for a one-way feed SSE handles free.
- Per-component socket lifecycles instead of one owned connection.
- Long-lived tokens in the WS URL query string.
- Trusting a backgrounded-tab socket without a liveness check on return.
