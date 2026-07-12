---
name: navigation
description: Navigation and routing for any app — typed routes, a single navigation graph, deep linking, and auth-gated flows. Use for setting up the router, typing routes/args, deep linking, auth-gated graphs, and tabs. Consult whenever adding a screen or changing navigation flow.
---

# Navigation & Routing

## Stack

Use the ecosystem's standard router (the framework default) unless there is a written justification
for an alternative. One place — the app shell — owns the navigation graph/route table; screens
request navigation, they don't own it.

## Type-safe routes (why: catch wrong args at compile time or at the boundary)

- Define routes as typed values (typed route objects, generated route helpers, or schema-validated
  params) — never bare string concatenation scattered through the app.
- Pass **IDs and small serializable values** as route args; load full objects from a
  repository/store on arrival. Large or non-serializable objects don't travel through routes.
- Validate every route arg that can arrive from outside (deep link, URL bar, notification) before use.

## Patterns

- **Auth gating**: switch the start destination / route subtree based on auth state at the graph
  level — don't guard inside individual screens.
- **Deep linking**: register the scheme/domain per platform, then treat the incoming URI as
  **untrusted input** — parse and validate args before navigating (see security). On platforms where
  the framework doesn't auto-route the URI, funnel it through one shared handler that the platform
  entry point feeds.
- **Tabs / parallel stacks**: keep tab destinations independent; share state via DI-provided
  holders/stores, not route args.

## Anti-patterns

- Passing large/non-serializable objects as route args — pass IDs and load from a repository.
- Conditional navigation logic scattered across screens instead of one graph-level decision.
- Stringly-typed routes instead of typed route definitions.

## Checklist

- [ ] Routes typed; one navigation graph owns the flow
- [ ] Auth flow gated at the graph level
- [ ] Deep-link args validated
- [ ] Only IDs/serializable data in route args

## Stack-specific notes

Everything above applies to any stack. Before wiring navigation, check `tech/<stack>/navigation.md`
in this same `.claude` directory (e.g. `tech/kotlin-multiplatform/navigation.md`) and read it if it
exists — it holds the stack's router choice, APIs, and gotchas. Add new stack-specific lessons
there, not here.
