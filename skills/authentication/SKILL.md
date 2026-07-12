---
name: authentication
description: Authentication and session handling for any app — OAuth/OIDC, token lifecycle, biometrics/step-up, and secure session storage. Use when implementing login, logout, token refresh, or biometric unlock. Consult for anything touching identity or sessions.
---

# Authentication

## Token lifecycle (why: security + reliability)

- Store access + refresh tokens in the platform's **secure storage** (Keychain/Keystore on mobile,
  OS credential store on desktop, httpOnly secure cookies on web) — never plain key-value storage,
  localStorage, or the app database.
- Attach the access token via the network client's auth middleware (see networking-api).
- On 401, refresh **once** and replay — refresh must be single-flight; concurrent requests wait for
  the same refresh rather than each triggering their own.
- On refresh failure, clear the session and switch to the auth flow at the navigation-graph level,
  not inside individual screens.

## OAuth / OIDC

Use an **Authorization Code + PKCE** flow via a maintained library for the platform — never the
implicit flow, never a hand-rolled one. Validate `state` and `nonce`. Handle the redirect/callback
via a registered, validated deep link or callback URL (treat its params as untrusted input).

## Biometrics / step-up (where applicable)

Gate access to the stored session with the platform biometric API behind a small interface. Always
provide a non-biometric fallback.

## Anti-patterns

- Tokens in plain storage, the app database, or client state objects.
- Hand-rolling refresh (concurrent refreshes / thundering herd) instead of single-flight middleware.
- Trusting redirect/deep-link params without validation.

## Checklist

- [ ] Tokens in secure storage only
- [ ] Single-flight refresh wired into the client
- [ ] PKCE + state/nonce validated
- [ ] Biometric/step-up gate with fallback where used

## Stack-specific notes

Everything above applies to any stack. Before implementing auth, check
`tech/<stack>/authentication.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/authentication.md`) and read it if it exists — it holds the stack's
concrete auth libraries and wiring. Add new stack-specific lessons there, not here.
