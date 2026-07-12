# Tech folders — stack-specific supplements

Skills in `skills/` are deliberately stack-agnostic. Everything tied to one language, framework, or
platform lives here instead, one folder per technology:

```
tech/<stack>/<area>.md
```

- `<stack>` — kebab-case technology name: `kotlin-multiplatform`, `react`, `react-native`,
  `flutter`, `swiftui`, `python-fastapi`, `nextjs`, …
- `<area>.md` — matches the skill it supplements: `networking-api.md` supplements
  `skills/networking-api/SKILL.md`, `foundations.md` supplements `skills/project-foundations/SKILL.md`.

## How they're used

Agents read the generic skill first, identify the project's stack from CLAUDE.md or the project
manifest, then read the matching `tech/<stack>/<area>.md` **if it exists**. A missing file is
normal — the generic skill fully applies on its own.

## Version policy (applies to every tech folder)

Tech files are **version-specific**, so they name a concrete version **only when stating a fact**
about a release — what it added, removed, or changed (e.g. "ZooKeeper was removed in Kafka 4.0").
They deliberately **do not pin a version to use**: a "Baseline" line names the *technology* and
says "current stable / LTS", never a fixed number (a number there would go stale the moment the
project moves to the next major). Resolve which version actually applies as follows:

1. **Existing project → its installed versions win.** Detect the real versions from the project's
   manifest/lockfile (package.json, build.gradle[.kts], pom.xml, libs.versions.toml, Dockerfile
   base image, cluster version) and match all guidance to them. If the project is older than a
   file's baseline, features the baseline assumes may not exist (and removed APIs may still be the
   right ones there) — adapt, don't force.
2. **Upgrades are explicit, never implied.** A version gap is a *finding* to report (or a
   `/upgrade-deps` proposal), not something to silently "fix" while doing feature work.
3. **New project / no version pinned yet → look it up live, then pick latest stable (prefer LTS).**
   Baselines written in these files go stale by design — at setup time, verify what is current via
   a **web search or the ecosystem's release page** (nodejs.org releases, spring.io, endoflife.date,
   the npm registry, …), prefer LTS where the ecosystem has one (Node even majors, Java LTS line),
   and record the chosen versions in CLAUDE.md. Update the tech file via `/retro` when reality has
   moved past its snapshot.
4. Baselines carry their verification date ("as of July 2026") — treat older baselines with
   proportionally more suspicion.

## Adding a new stack

1. Create `tech/<stack>/`.
2. Add only the `<area>.md` files you have real, non-obvious content for — concrete library
   choices, exact wiring, version compatibility matrices, and gotchas that cost time. Don't restate
   the generic skill.
3. Start each file with a one-line note naming the skill it supplements.
4. Let `/retro` grow the folder over time — stack-specific lessons learned in sessions get routed
   here automatically.

## Available stacks

- `android-native/` — Android-only Kotlin + **Jetpack Compose** (AndroidX/Jetpack, Hilt, Retrofit,
  Room). Single platform — pick this over `kotlin-multiplatform` when there is no iOS/shared
  target, and over `android-native-xml` when the UI is Compose. See its README.md for the file index.
- `android-native-xml/` — Android-only Kotlin + the **XML/View system** (layouts, Fragments,
  Navigation Component, Material Components). Self-contained: its backend guidance
  (networking/persistence/auth/etc.) mirrors `android-native` but is written in full here, so the
  stack installs and works on its own. See its README.md for the file index.
- `kotlin-multiplatform/` — Kotlin Multiplatform + Compose Multiplatform (Android + iOS). See its
  README.md for the file index.
- `react-native/` — React Native (New Architecture, Hermes V1; Expo or bare, Android + iOS).
  See its README.md for the file index.
- `react/` — React for the web (React Compiler; Vite SPA or Next.js / React Router /
  TanStack Start). See its README.md for the file index.
- `node-express/` — Node.js + Express backend with MongoDB (Kafka/Redis optional —
  their folders below). See its README.md for the file index.
- `spring-boot/` — Java + Spring Boot backend (Spring Framework, Spring Data, spring-kafka).
  See its README.md for the file index.
- `docker/` — **infrastructure folder**: containerized dev/build/ship (Compose,
  BuildKit). Composes with an app stack (`--stack node-express,docker`).
- `kubernetes/` — **infrastructure folder**: orchestration on top of docker/ (kustomize,
  GitOps). Composes with an app stack + docker.
- `kafka/` — **infrastructure folder**: the broker side of Apache Kafka (KRaft, topics,
  retention, ACLs, share groups). The client side lives in each app stack's messaging-queues.md.
- `redis/` — **infrastructure folder**: the server side of Redis (eviction/durability posture,
  Streams vs pub/sub, ACLs). The client side lives in each app stack's files.

App-stack folders (what the code is written in) and infrastructure folders (how it's built and
run) are meant to be combined — a production backend is typically
`--stack node-express,docker,kubernetes`.
