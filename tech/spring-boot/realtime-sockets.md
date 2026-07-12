# Realtime Sockets (Java + Spring Boot server side)

> **Spring Boot supplement** to `skills/realtime-sockets/SKILL.md`. Read the generic skill first —
> you're the server: the authority clients must trust. Baseline: current stable Spring Boot.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pick the transport by need (same rule as every backend)

- **Server-push only** (notifications, progress, feeds): **SSE** — `SseEmitter` in MVC (works
  well with virtual threads) or `Flux<ServerSentEvent>` in WebFlux. Simpler than WebSocket,
  HTTP-native, browsers auto-reconnect.
- **Bidirectional**: **Spring WebSocket**. Two flavors:
  - **STOMP over WebSocket** (`@EnableWebSocketMessageBroker`, `@MessageMapping`,
    `SimpMessagingTemplate`) — you get subscriptions/topics/routing for free; the pragmatic
    default for app messaging.
  - Raw `WebSocketHandler` when you own a custom protocol.
- A Socket.IO client **cannot** talk to a Spring WebSocket/STOMP endpoint (protocol mismatch —
  generic skill rule); align with what the clients actually speak.

## Scaling past one instance

The in-memory simple broker is single-instance. Multi-instance STOMP needs a **broker relay**
(RabbitMQ/ActiveMQ STOMP broker) or an external fan-out (Redis pub/sub / Kafka) behind your own
session registry — plus sticky sessions or WebSocket-only transport at the load balancer. Same
"instance A's events must reach instance B's sockets" problem as every stack; solve it before the
second replica, not after.

## Server responsibilities

- **Auth in the handshake**: WebSocket handshake runs through the Spring Security filter chain —
  authenticate there (session or token), reject unauthenticated upgrades; the `Principal` rides
  along into `@MessageMapping` methods. For STOMP, a `ChannelInterceptor` on CONNECT validates
  tokens sent as STOMP headers.
- **Identity from the Principal, never the payload**; authorize per destination
  (message-security DSL or checks in handlers); validate every inbound payload (Bean Validation
  on the message record).
- **Snapshot on subscribe**: send current state when a client subscribes to a topic so
  reconnecting clients resync — never assume they saw prior events.
- Wire heartbeats (STOMP heartbeat settings) so dead connections are detected; bound session
  buffers (`setSendBufferSizeLimit`) so one slow client can't hold heap hostage.

## Anti-patterns

- Trusting user ids inside message payloads.
- Simple broker + two replicas ("half the events are missing").
- Unbounded per-session send buffers; broadcasting entity graphs instead of small DTO events.
- Skipping handshake auth and "checking later" per message.
