# Legacy Onboarding & Upgrades (Java + Spring Boot)

> **Spring Boot supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first.
> Baseline target: current stable Spring Boot / matching Spring Framework / current Java LTS.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The compatibility matrix

Boot minor ↔ Spring Framework ↔ Java baseline ↔ Jakarta EE level ↔ every `spring-*` and
third-party starter. **The Boot BOM is the matrix** — the audit's first question is "which Boot
version, and is it in OSS support?" (~12 months per minor; an EOL minor means unpatched CVEs).
`spring-boot-properties-migrator` flags renamed properties during hops.

## Audit points specific to legacy Spring

- **The generation markers**: `javax.*` imports = pre-Boot-3 (the big Jakarta rename lives between
  you and current); `WebSecurityConfigurerAdapter` = pre-Security-5.7; XML config/`web.xml` =
  another era; `RestTemplate`-everywhere, field injection, `@Data` entities, H2-based tests,
  `ddl-auto: update` — each maps to a file in this folder.
- Java version: 8 and 11 are common findings; Boot 3+ requires 17, Boot 4 wants 17+ (25
  recommended). The Java hop and the Boot hop are separate steps — never one PR.
- Actuator exposure (security.md), missing health-group wiring, no graceful-shutdown
  verification — the production-behavior audit is usually all findings.

## Upgrade sequencing (the tooling is unusually good — use it)

1. Green build + test suite first (generic rule). Thin test coverage → characterization tests
   around critical endpoints (`@WebMvcTest` + golden responses) before touching versions.
2. **OpenRewrite is the way**: the `spring-boot-upgrade` recipes automate the mechanical majority
   of each hop — Jakarta rename, property renames, deprecated-API swaps
   (`rewrite-spring` recipes per target version). Run the recipe, review the diff, fix the
   remainder by hand. Spring Boot Migrator and the properties-migrator assist.
3. **One Boot minor at a time** through the path (2.7 → 3.0 is the Jakarta cliff — biggest single
   step; then 3.x minors → 4.0 → 4.1), building and running the suite at each stop. Java version
   hops (11 → 17 → 21/25) slot between Boot hops, each its own change.
4. Third-party libraries that lag Jakarta/Boot majors are the schedule risk — inventory them first
   (the generic skill's dependency-risk audit), find successors early.
5. After arrival: adopt current idioms incrementally (records, RestClient, virtual threads,
   JSpecify) per file-in-this-folder guidance — not as part of the upgrade PRs.

## Anti-patterns

- Skipping Boot minors or bundling the Java hop, the Boot hop, and refactors into one PR.
- Hand-doing what OpenRewrite recipes automate (and hand-missing half of it).
- Staying on an EOL minor "because upgrades are risky" — unpatched CVEs are the riskier default.
- Pre-3.0 tutorials/answers applied to a Jakarta-era codebase (`javax` snippets that won't compile).
