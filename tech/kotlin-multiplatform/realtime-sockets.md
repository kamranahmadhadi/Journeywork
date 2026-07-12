
# Realtime Sockets (Socket.IO via kmp-socketio)

> **Kotlin Multiplatform (Compose) supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack — why kmp-socketio (not raw Ktor WebSockets)

Socket.IO is **not** raw WebSockets — it has its own Engine.IO handshake, packet framing, namespaces,
rooms, acks, and polling fallback, so a plain Ktor `webSocket {}` cannot talk to a Socket.IO server.
The original app's backend is Socket.IO, so the client must speak Socket.IO too.

- **`com.piasy:kmp-socketio`** — a pure Kotlin Multiplatform Socket.IO client (MIT). Targets include **Android + iOS** (and JVM/JS/native), so it lives in `commonMain` — no platform socket code.
- It is **Ktor-backed**: you provide a shared `HttpClient` with the **WebSockets plugin** installed via `IO.Options.httpClient`, which aligns it with the rest of the stack (networking-api).
- Verify the artifact version and that its Socket.IO protocol version matches your server (it follows the official Socket.IO Java-client conventions). Pin the version in the catalog.
- Wrap it in a **`data/socket` module** — screens, ViewModels, and repositories never touch `IO`/`Socket` directly. Expose incoming events as a `Flow<ServerEvent>` and outgoing intents via a `suspend send(...)`.

```kotlin
// data/socket — commonMain. Behind an interface; UI/VM never import kmp-socketio.
val opt = IO.Options().apply {
    httpClient = sharedHttpClient // Ktor HttpClient with WebSockets plugin (see networking-api)
    // handshake auth (token from secure storage) + reconnection per the Socket.IO Java-client
    // conventions — confirm the exact Options field names against the kmp-socketio version in use.
}
IO.socket(BuildKonfig.SOCKET_URL, opt) { socket ->
    socket.on(Socket.EVENT_CONNECT) { /* update connection state */ }
    socket.on("turn:started") { args -> /* parse + emit into the Flow */ }
    socket.open()
}
// emit intents: socket.emit("roll:request", payloadJson)
```

## The cardinal rule: server-authoritative

- The client emits **intents** (`roll:request`, `move:request`). The server emits **facts**
  (`turn:started`, `dice:rolled`, `token:moved`, `score:updated`, `game:won`).
- The client **never** emits a dice value, a score, or a winner. The server computes every outcome —
  anything else makes cheating trivial (a patched APK rolls sixes forever).
- **Player identity comes from the authenticated socket session, never from the event payload.** The
  server resolves "who sent this" from the handshake-authenticated connection, checks it is that
  player's turn, and silently ignores out-of-turn or impersonated intents (same guard philosophy as
  the engine: illegal action → state unchanged, not a crash).
- **Reuse the pure engine server-side.** `board/`/`engine/`/`turn/` are pure Kotlin in `commonMain`
  with zero Compose/platform imports — the same `reduceTurn` + `DieRoller` seam run on a JVM/Ktor
  server as the rules authority. The client's copy is for optimistic prediction/rendering only —
  server events are the truth and correct it.

## Event protocol

- Socket.IO event args arrive untyped (String/`JsonElement`/binary). **Parse every payload with kotlinx.serialization into a `@Serializable` type before it touches a ViewModel/store**; drop + log unknown or malformed events — never apply them.
- Keep the event-name → payload type mapping in **one place** (a `sealed interface ServerEvent` + a decode function), so there's no stringly-typed `on`/`emit` scattered around.
- Server events map onto the existing `TurnAction` variants — applying a validated server event becomes "dispatch the corresponding action into the pure machine".
- Version the protocol (a `v` field or versioned event names) so old clients fail loudly, not weirdly.

## Connection lifecycle (mobile reality)

- **Auth in the handshake** (a bearer token from secure storage passed via `IO.Options`); WSS/HTTPS everywhere beyond local dev.
- **Reconnect/resume is a feature, not an edge case** — mobile sockets drop on backgrounding and
  network switches. Socket.IO auto-reconnects, but on rejoin you must request a **full state snapshot**
  for the room/game id and resync; never blind-replay missed events. Expect duplicates and out-of-order
  delivery; make event application idempotent where possible. The snapshot is just the `@Serializable`
  `TurnState` — it survives the JSON round-trip by design (see game-engine).
- Track and surface connection state (connected / reconnecting / dropped) in `UiState` using the
  Socket.IO lifecycle events (`EVENT_CONNECT`, `EVENT_DISCONNECT`, `EVENT_CONNECT_ERROR`); pause turn
  timers' UI expectations while disconnected.
- Handle Android/iOS background→foreground transitions explicitly (lifecycle-aware collection).

## Security & logging

- Treat every server payload as untrusted input (same as deep links / push payloads).
- Never log handshake auth, tokens, or full payloads with identifiers in release builds.

## Testing

- Mock at the **socket boundary** — put kmp-socketio behind your `data/socket` interface and test with a fake that emits a scripted `Flow<ServerEvent>` and records sent intents. Store/reducer logic stays testable with zero network.
- Test reconnect/resume, duplicate events, out-of-order events, and malformed payloads explicitly (Turbine).
- Maestro E2E for the critical path still applies once a dev server exists.

## Anti-patterns

- Reaching for raw Ktor `webSocket {}` against a Socket.IO server (incompatible protocol).
- Client computing dice/score/winner locally and emitting it (or a server trusting it).
- `IO`/`Socket` imported in a composable/ViewModel/repository instead of `data/socket`.
- Applying an event payload to a store without kotlinx.serialization parsing.
- Ignoring reconnection/resync — the #1 source of desync bugs on mobile.
- Building the socket layer before the offline game is complete (premature scaffolding).

## Checklist

- [ ] All socket access behind `data/socket`; events exposed as `Flow`; kmp-socketio version pinned + protocol matched to the server
- [ ] Client emits intents only; all outcomes are server events
- [ ] Every payload kotlinx.serialization-parsed (sealed types); unknown events dropped + logged
- [ ] Handshake auth + WSS; nothing sensitive logged
- [ ] Reconnect → snapshot resync implemented and tested
- [ ] Pure engine shared/reused server-side as the authority
