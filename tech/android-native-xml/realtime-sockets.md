# Realtime & Sockets

> **Android-native (Kotlin + XML/Views) supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pick the transport (match the server)

- **OkHttp `WebSocket`** (`client.newWebSocket(request, listener)` + `WebSocketListener`) — the default
  if you already have OkHttp; reuses the shared client, interceptors, and TLS config.
- **Ktor client WebSockets** (`install(WebSockets)`, `client.webSocket { }`) — coroutine-native frames,
  good if the app is Ktor-based.
- **Socket.IO** (`io.socket:socket.io-client`) is **not** raw WebSocket — it's a protocol *on top* with
  its own handshake, packet framing, rooms, and acks. You **cannot** talk to a Socket.IO server with a
  bare `WebSocket`, nor vice versa. Confirm which the backend speaks before choosing a client.

## Expose events as a Flow via `callbackFlow`

Bridge the listener callbacks into a cold `Flow` so the rest of the app stays coroutine-idiomatic;
`awaitClose` guarantees the socket closes when the last collector leaves:

```kotlin
fun messages(): Flow<SocketEvent> = callbackFlow {
    val ws = client.newWebSocket(request, object : WebSocketListener() {
        override fun onMessage(ws: WebSocket, text: String) { trySend(SocketEvent.Message(text)) }
        override fun onFailure(ws: WebSocket, t: Throwable, r: Response?) { close(t) }
        override fun onClosing(ws: WebSocket, code: Int, reason: String) { channel.close() }
    })
    awaitClose { ws.close(1000, null) }
}
```

## Own the connection in a repository; collect in the Fragment

One connection lives in a **repository/manager** owned by a `ViewModel` and scoped to `viewModelScope`
(or an app-scoped `CoroutineScope` when it must outlive a single screen) — not one socket per screen.
The Fragment collects the exposed `Flow`/`StateFlow` inside `repeatOnLifecycle(STARTED)`, so collection
stops when the view isn't visible and survives rotation without churning the connection. **Disconnect
when the app backgrounds** and reconnect on return (observe `ProcessLifecycleOwner`); a socket held open
in the background is drained by Doze and wastes battery. Multiplex all screens over the single connection.

## Reconnect, heartbeat, and trust the server

- **Exponential backoff with jitter** on drop — `min(cap, base * 2^attempt) ± random` — so a fleet
  doesn't reconnect in a thundering herd. Reset the attempt counter on a clean connect.
- **Heartbeat/ping** to detect half-open sockets the OS never signals (OkHttp `pingInterval`, or an
  app-level ping/pong). No pong within the window → force-close and reconnect.
- **Server-authoritative state**: the socket delivers deltas, but state may drift across reconnects.
  On (re)connect, **fetch a snapshot / resync** from the server (or replay from a cursor) — never treat
  the local accumulation as truth.

## When it must survive backgrounding

If the connection genuinely must stay open in the background (live call, turn-by-turn), run it in a
**foreground service** with the correct **`foregroundServiceType`** (e.g. `dataSync`, `mediaPlayback`,
`connectedDevice`) declared in the manifest and a visible notification — Android 14+ enforces the typed
declaration and its runtime permission. Otherwise, disconnect on background; don't fight Doze.

## Anti-patterns

- Assuming Socket.IO is "just WebSocket" and pointing a raw `WebSocket` at it (protocol mismatch, silent failure).
- Opening the socket from a Fragment or re-creating it per screen, so rotation or navigation churns connections.
- No backoff (tight reconnect loop hammering the server) or backoff without jitter (synchronized herds).
- Holding the socket open in the background with no foreground service — killed by Doze, drains battery.
- Trusting locally-accumulated deltas instead of resyncing an authoritative snapshot after a reconnect.

## Checklist

- [ ] Transport matches the server (raw WebSocket vs. Socket.IO confirmed); shared OkHttp/Ktor client reused
- [ ] Events surfaced as a `Flow` (`callbackFlow` + `awaitClose`); connection owned by a `viewModelScope`/app-scoped repository, collected via `repeatOnLifecycle`
- [ ] Disconnect on background; reconnect with exponential backoff + jitter and a heartbeat/ping
- [ ] Resync authoritative state on reconnect; foreground service (typed) only if it must survive backgrounding
