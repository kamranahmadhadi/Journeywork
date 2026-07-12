# Project Foundations (Node.js + Express backend)

> **Node/Express supplement** to `skills/project-foundations/SKILL.md`. Read the generic skill
> first. **Baseline: current Node LTS + current stable Express + TypeScript**, with current stable MongoDB as
> the primary store. Kafka and Redis are **optional per project** — client-side notes live in
> messaging-queues.md here; server-side guidance in `tech/kafka/` and `tech/redis/`.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Toolchain

- **Node LTS** (the current even-numbered major) — even-numbered majors are the LTS lines; production runs LTS
  only. Pin whichever LTS the project uses: `"engines": { "node": ">=24 <25" }`-style range + the
  same version in CI and the Docker base image.
- **Express 5** (stable line; 5.1 became npm's default `latest` in 2025). The headline change:
  **rejected promises in handlers/middleware auto-forward to the error middleware** — no more
  `wrapAsync`/`express-async-errors` hacks. Also: path syntax changed (see networking-api.md),
  `req.query` is a getter, several deprecated 4.x APIs are gone (see legacy-onboarding.md).
- **TypeScript strict**, ESM (`"type": "module"`). Dev loop: `node --watch` + **tsx** (or Node's
  built-in type-stripping, which runs erasable TS directly — fine for dev; ship compiled `tsc`
  output to production either way so what runs is what type-checked).
- Node built-ins replace old dependencies: `node --env-file=.env` (dotenv), `node --watch`
  (nodemon), built-in `fetch`/undici, `node:test` if you prefer it over Vitest.

## Project bootstrap

No blessed generator — assemble thin: `express`, `zod`, `pino` (structured logging), your DB/broker
clients, and the quality toolchain (see code-quality.md). Split **`app.ts`** (builds and returns the
Express app) from **`server.ts`** (listens, wires shutdown) — supertest imports the app without
binding a port.

## Configuration (fail fast)

Parse ALL env config through one zod schema at startup and export the typed result — a missing
`MONGO_URL` should kill the process at boot with a clear message, not surface as a 3 a.m. runtime
error. Never default `NODE_ENV` to production behavior implicitly; never commit `.env` (commit
`.env.example`).

## Local infra

One `docker-compose.yml` runs the dependencies the project actually uses — MongoDB, plus Kafka
(single-node KRaft, no ZooKeeper) and/or Redis when the project runs them. `docker compose up` +
`npm run dev` is the whole onboarding; document it in CLAUDE.md.

## Checklist

- [ ] The project's Node LTS pinned identically in engines + CI + Dockerfile; lockfile committed
- [ ] Error handling matches the project's Express major (5: async auto-forwarding; 4: wrappers still required)
- [ ] TS strict, ESM; prod runs compiled output
- [ ] Env validated by zod at boot; `.env.example` committed; compose file for local infra
