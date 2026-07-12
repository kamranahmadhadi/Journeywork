---
name: realtime-sockets
description: Realtime transport for any app (WebSocket, Socket.IO, SSE) — server-authoritative protocols, intent/fact event design, validated payloads, reconnect/resume, and handshake auth. Use when building or changing a realtime layer (multiplayer, live updates, chat, collaboration).
---

# Realtime Sockets

## Structure

Wrap the transport (WebSocket, Socket.IO, SSE, or a realtime service SDK) in **one module** behind
an interface. Screens, state holders, and repositories never touch the raw socket — they see a
typed stream of incoming events and a typed `send(intent)` for outgoing messages.

Know your protocol: Socket.IO is **not** raw WebSockets (it adds its own handshake, framing,
namespaces, acks, and fallbacks) — a plain WebSocket client cannot talk to a Socket.IO server, and
vice versa. Match the client library to the server's actual protocol and pin its version.

## The cardinal rule: server-authoritative

- The client emits **intents** ("request X"). The server emits **facts** ("X happened"). For
  anything competitive or billable, the client never computes outcomes locally and announces them —
  a patched client would cheat.
- **Sender identity comes from the authenticated connection, never from the event payload.** The
  server resolves "who sent this" from the handshake-authenticated session, checks authorization,
  and silently ignores out-of-turn or impersonated intents (state unchanged, not a crash).
- Client-side prediction is fine for responsiveness — but server events are the truth and correct it.

## Event protocol

- Event payloads arrive untyped. **Parse every payload into a typed model before it touches state**;
  drop + log unknown or malformed events — never apply them.
- Keep the event-name → payload-type mapping in **one place** (a closed set of event types + one
  decode function) — no stringly-typed handlers scattered around.
- Version the protocol (a version field or versioned event names) so old clients fail loudly, not weirdly.

## Connection lifecycle (mobile/web reality)

- **Auth in the handshake** (token from secure storage); WSS/TLS everywhere beyond local dev.
- **Reconnect/resume is a feature, not an edge case** — connections drop on backgrounding and
  network switches. On rejoin, request a **full state snapshot** and resync; never blind-replay
  missed events. Expect duplicates and out-of-order delivery; make event application idempotent.
  Design the snapshot as plain serializable state (see domain-core).
- Track and surface connection state (connected / reconnecting / dropped) in UI state; pause
  time-sensitive UI expectations while disconnected.
- Handle background→foreground transitions explicitly.

## Security & logging

- Treat every server payload as untrusted input (same as deep links / push payloads).
- Never log handshake auth, tokens, or full payloads with identifiers in release builds.

## Testing

- Mock at the **socket boundary** — test with a fake that emits a scripted event stream and records
  sent intents; state logic stays testable with zero network.
- Test reconnect/resume, duplicate events, out-of-order events, and malformed payloads explicitly.

## Anti-patterns

- A raw WebSocket client pointed at a Socket.IO server (incompatible protocol), or vice versa.
- Client computing authoritative outcomes locally and emitting them (or a server trusting them).
- The socket library imported in UI/state-holder code instead of the one transport module.
- Applying an event payload to state without parsing/validation.
- Ignoring reconnection/resync — the #1 source of desync bugs.

## Checklist

- [ ] All socket access behind one module; events exposed as a typed stream; client protocol matched to the server
- [ ] Client emits intents only; outcomes are server events; identity from the session
- [ ] Every payload parsed into typed models; unknown events dropped + logged; protocol versioned
- [ ] Handshake auth + TLS; nothing sensitive logged
- [ ] Reconnect → snapshot resync implemented and tested

## Stack-specific notes

Everything above applies to any stack. Before building the realtime layer, check
`tech/<stack>/realtime-sockets.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/realtime-sockets.md`) and read it if it exists — it holds the stack's
client library and wiring. Add new stack-specific lessons there, not here.
