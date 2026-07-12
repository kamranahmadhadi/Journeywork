# Platform Interop (React, web — the browser is the platform)

> **React (web) supplement** to `skills/platform-interop/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The pattern: browser APIs behind interfaces

The "platform" is the browser. Wrap non-trivial browser APIs (clipboard, geolocation, media
devices, file system access, notifications, storage) in small typed modules in `core/`/`data/` —
components consume your interface, tests swap a fake, and SSR doesn't explode on `window`.

- **Feature-detect, never UA-sniff**: `if ('share' in navigator)`. Check support on caniuse/MDN
  baseline; provide a fallback or hide the affordance — a button that throws on Firefox is a bug
  you shipped knowingly.
- **Permissions**: query state first where possible (`navigator.permissions.query`), request
  in response to a user gesture with context (same pre-prompt logic as push-notifications.md);
  handle `denied` as a designed state.
- **SSR safety**: browser-API access lives in effects/handlers or is `typeof window` guarded inside
  the wrapper — not scattered through components.

## Heavy work: Web Workers & WASM

- CPU-heavy computation (parsing, crypto, image processing) goes to a **Web Worker** — the main
  thread is for rendering. **Comlink** makes a worker a typed async interface. Vite's
  `new Worker(new URL(...), { type: 'module' })` handles bundling.
- **WASM** for existing native libs or hot numeric kernels (usually *inside* a worker); load via
  the bundler's wasm support.
- `SharedWorker`/`BroadcastChannel` for multi-tab coordination (one socket for N tabs — see
  realtime-sockets.md).

## Service workers & PWA (adopt deliberately, not by default)

Offline/installability/push need a **service worker** — use the framework's PWA plugin
(vite-plugin-pwa/Workbox) rather than hand-rolling caching. A stale SW cache serving an old app is
the classic self-inflicted outage: version it, and prompt users to reload on update
(`skipWaiting` flow). If you don't need offline/push, don't ship one.

## Anti-patterns

- `navigator.*`/`window.*` calls sprinkled through components (untestable, SSR-hostile).
- UA sniffing; assuming Chrome-only APIs exist everywhere.
- A hand-rolled service worker with cache logic no one can reason about.
- Blocking the main thread with work a worker should own, then memoizing around the symptom.
