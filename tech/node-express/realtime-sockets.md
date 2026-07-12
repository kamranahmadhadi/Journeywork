# Realtime Sockets (Node.js server side)

> **Node/Express supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first —
> here you're the *server*: the authority the generic skill says clients must trust. Baseline:
> current stable Socket.IO server / ws.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Socket.IO server** when you want rooms, acks, auto-reconnect handshakes, and fallbacks —
  attach it to the same HTTP server as Express. **`ws`** when you want bare WebSocket and own the
  protocol. Match what the clients speak (Socket.IO ≠ raw WS — generic skill rule).
- **Scaling past one instance requires two things**: an **adapter** that fans events out across
  instances — without one, clients on instance A never hear events emitted on instance B — and
  **sticky sessions** at the load balancer (or WebSocket-only transport) so a connection's
  requests land on one instance. The standard adapter is `@socket.io/redis-adapter` (requires
  Redis — `tech/redis/`); `@socket.io/mongo-adapter` covers projects that run no Redis.

## Server responsibilities (the authority side of the generic skill)

- **Auth in the handshake**: Socket.IO middleware (`io.use`) validates the session cookie/token
  before the connection completes; attach the typed user to the socket. Reject, don't accept-then-
  ignore.
- **Identity from the socket, never the payload**: handlers use `socket.data.user`, validate the
  sender is allowed to perform each intent, and silently drop out-of-turn/impersonated ones.
- **zod-parse every incoming event** (clients are untrusted); rate-limit per socket
  (rate-limiter-flexible) — a socket is an unauthenticated-until-proven-otherwise firehose.
- **Snapshot on join/rejoin**: emit full state for the room on connect so reconnecting clients
  resync (the client-side generic rule assumes you provide this); keep event application
  idempotent with sequence numbers where order matters.
- Emit to **rooms** (`io.to(roomId).emit`), not by iterating sockets; membership changes on
  join/leave/disconnect are part of state, handle all three.

## Lifecycle

Wire socket shutdown into the graceful-shutdown sequence (ci-cd-release.md): `io.close()` notifies
clients before the process exits so they reconnect to healthy instances instead of timing out.
Monitor connection counts and event throughput per instance.

## Anti-patterns

- Trusting `userId` fields inside event payloads.
- Multi-instance deployment without a scaling adapter ("works locally, half the events missing in prod").
- Broadcasting query-sized payloads to rooms instead of ids + fetch.
- No handshake auth — authenticating per-event instead (or worse, never).
