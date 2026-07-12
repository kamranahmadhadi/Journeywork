# React (web) — stack supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Concrete React-for-web guidance supplementing the generic skills in `skills/`. Each file matches
the skill of the same area; read the generic SKILL.md first. For React Native, use
`tech/react-native/` instead — this folder is browser-target React.

**Baseline: current stable React** with the **React Compiler**. *Example, as of July 2026
(illustrative, not a pin): React 19.2 with React Compiler 1.0.* What that implies everywhere in
these files: Actions/`useActionState`/`useOptimistic` and
form actions are first-class; `<Activity />` and `useEffectEvent` are available; the compiler owns
memoization (hand-`useMemo`/`useCallback` is legacy style); `eslint-plugin-react-hooks` v6 carries
the compiler rules; CRA is dead — Vite or a full-stack framework (Next.js App Router, React Router
framework mode, TanStack Start) is the starting point, chosen per app in foundations.md.

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | framework decision tree, 19.2 feature baseline, compiler adoption, public-env-var truth |
| architecture-patterns.md | architecture-patterns | src/ feature-first, server/client component boundary, 'use client' at the leaves |
| navigation.md | navigation | router per framework, URL-as-state, zod'd params, focus/scroll on route change |
| state-management.md | state-management | server/URL/local/shared decision order, 19 primitives, compiler-era memo rules |
| data-fetching.md | data-fetching | TanStack Query v5 vs RSC/server-actions paths — and not mixing them |
| networking-api.md | networking-api | fetch doesn't reject on 4xx, zod at the boundary, AbortSignal.timeout, CORS truth |
| authentication.md | authentication | httpOnly-cookie sessions over localStorage tokens, BFF PKCE, CSRF |
| persistence-storage.md | persistence-storage | localStorage vs IndexedDB (idb) vs cookies, versioned + zod-parsed reads |
| forms-validation.md | forms-validation | 19 form actions + useActionState vs react-hook-form+zod, server revalidation |
| ui-design-system.md | ui-design-system | CSS custom-property tokens, Tailwind v4 + shadcn/Radix, no-flash dark mode |
| accessibility.md | accessibility | semantic HTML first, SPA route-change focus, WCAG 2.2, jest-axe floor |
| animations-gestures.md | animations-gestures | CSS → View Transitions → Motion escalation, transform/opacity only, FLIP |
| testing.md | testing | Vitest + RTL + user-event + MSW, browser mode, Playwright E2E, RSC test split |
| performance.md | performance | Core Web Vitals in the field, 19.2 performance tracks, compiler-era fixes, size budgets |
| security.md | security | XSS/CSP, server actions are public endpoints, bundle-is-public, supply chain |
| ci-cd-release.md | ci-cd-release | preview deploys, immutable-asset caching, stale-chunk reloads, instant rollback |
| internationalization.md | internationalization | i18next/Lingui + built-in Intl, html lang, logical CSS properties for RTL |
| push-notifications.md | push-notifications | Web Push + VAPID service worker, pre-prompt permission UX, iOS PWA-only reality |
| platform-interop.md | platform-interop | browser APIs behind interfaces, feature detection, Web Workers/WASM, PWA discipline |
| realtime-sockets.md | realtime-sockets | SSE vs WebSocket, tab throttling/bfcache, cookie-auth handshake, SharedWorker |
| legacy-onboarding.md | legacy-onboarding | CRA escape hatch, 17→18→19→19.2 sequencing, compiler adoption via hooks-lint |
| code-quality.md | code-quality | tsc in the loop, hooks-lint v6 as compiler readiness, Biome caveat |
