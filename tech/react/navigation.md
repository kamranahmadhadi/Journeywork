# Navigation & Routing (React, web)

> **React (web) supplement** to `skills/navigation/SKILL.md`. Read the generic skill first.
> Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack (follows the framework choice in foundations.md)

- **Next.js**: the App Router file convention; typed routes via its generated types.
- **React Router v7**: file/config routes; framework mode adds loaders/actions + typegen.
- **TanStack Router**: the strongest **compile-time typed** routing (paths, params, and search
  params all type-checked) — the pick when route-type safety is a priority in a Vite SPA.

## URL is state

The URL is the web's deep link — treat it as the source of truth for anything shareable/refreshable:
active tab, filters, pagination, selected item. Typed **search params** (TanStack Router's zod
validation, or `useSearchParams` + a zod schema) beat component state that evaporates on refresh.
Client state stores are for state that *shouldn't* be in the URL.

## Patterns

- **Validate every param** (path + search) with zod at the route boundary — URLs are typed by hand
  and shared; garbage arrives. Render a typed not-found/invalid state, don't crash.
- **Auth gating**: layout-level route guards (protected layout routes / loader redirects /
  middleware in Next) — never per-component checks scattered through screens. Remember client
  guards are UX, not security — the server must enforce (see security.md).
- **Code splitting**: per-route `React.lazy`/dynamic imports are the highest-leverage bundle split;
  frameworks do it automatically — don't defeat it with eager barrel imports.
- **Scroll + focus on navigation**: restore scroll and move focus to the new content/h1 on route
  change (frameworks handle scroll; focus is usually on you — it's an a11y requirement, see
  accessibility.md).
- 19.2's `<Activity />` fits tab-like sub-navigation where switching back must preserve
  state/scroll without staying mounted-visible.

## Anti-patterns

- Filters/tabs/pagination in `useState` that a refresh or shared link loses.
- Stringly-built paths (`'/user/' + id`) when the router has typed helpers.
- Redirect chains for auth checks that flash protected content first (gate in the loader/layout,
  before render).
