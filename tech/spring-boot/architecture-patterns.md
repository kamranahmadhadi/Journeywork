# Architecture Patterns (Java + Spring Boot)

> **Spring Boot supplement** to `skills/architecture-patterns/SKILL.md`. Read the generic skill
> first. Baseline: current stable Spring Boot, current Java LTS.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Package by feature, not by layer

```
com.acme.app
├── AppApplication.java        @SpringBootApplication
├── order/                     controller, service, repository, dto, domain — together
├── billing/
├── common/                    error types, shared config, cross-cutting concerns
└── config/                    @Configuration classes (security, web, clients)
```

`controller/`, `service/`, `repository/` as top-level packages scatters every feature across the
tree and makes visibility meaningless. Package-by-feature lets **package-private** classes enforce
the boundary — a feature's repository simply isn't visible to other features. Enforce the rules
with **ArchUnit** tests (layer dependencies, no cross-feature internals) or Spring Modulith if the
app grows modular-monolith ambitions.

## The layer rule, Spring edition

- **Controllers** are thin HTTP adapters: validated request DTO in (records), call the service,
  response DTO out. No business logic, no repository access, no entities in signatures.
- **Services** hold business logic and own **transaction boundaries** (`@Transactional` on service
  methods, not repositories or controllers). Plain-Java testable with mocked repositories.
- **Repositories** = Spring Data interfaces or JDBC/JPA implementations; queries live here only.
- **Domain** logic that's pure (pricing, rules — see skills/domain-core) lives in plain classes
  with no Spring annotations at all: constructed, not injected; tested without a context.

## Dependency injection discipline

- **Constructor injection only** — final fields, no `@Autowired` on fields (untestable, hides
  dependencies, NPEs in tests). A constructor with eight dependencies is a class doing eight
  things; split it.
- Beans are wired in `@Configuration` classes or via stereotypes; avoid `@ComponentScan` tricks
  and `ApplicationContext.getBean()` lookups in application code.
- Cross-feature communication: the other feature's **service interface**, or application events
  (`ApplicationEventPublisher` — with `@TransactionalEventListener` when it must follow commit)
  for decoupling; Kafka for cross-service (messaging-queues.md).

## Anti-patterns

- Entities (`@Entity`) leaking through controllers into JSON (couples the wire format to the
  schema and lazy-loads in serializers — see data-fetching.md).
- Field injection; `@Transactional` on controllers or private methods (silently doesn't proxy).
- God `@Service` classes orchestrating unrelated features; `util` packages of static grab-bags.
- Business rules living in controllers or, worse, in JPA entity lifecycle callbacks.
