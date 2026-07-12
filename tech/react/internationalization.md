# Internationalization (React, web)

> **React (web) supplement** to `skills/internationalization/SKILL.md`. Read the generic skill
> first. Baseline: current stable React.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **react-i18next** (runtime, most common), **Lingui** (compile-time extraction, smaller runtime),
  or **FormatJS/react-intl** (ICU-first) — one catalog per locale, lazy-loaded per locale so users
  don't download every language.
- **`Intl` is built into every browser** — `Intl.DateTimeFormat`, `Intl.NumberFormat`,
  `Intl.PluralRules`, `Intl.RelativeTimeFormat`, `Intl.ListFormat` handle all date/number/plural
  formatting. No moment-with-locales, no format polyfill bundles.
- Locale resolution: user setting → `Accept-Language`/`navigator.languages` fallback; persist the
  choice; in SSR apps resolve on the server so the first paint is already localized.

## Standards

- Every user-facing string through `t('key')` from day one; namespaced keys. ICU plurals and
  placeholders — never concatenation, never `count === 1` branches.
- Set **`<html lang>`** to the active locale (screen-reader pronunciation depends on it) and keep
  it updated on locale switch.
- Localized routes/URLs (`/de/pricing`) with `hreflang` links if SEO matters — per-locale content
  discoverability is an i18n concern, not an afterthought.
- Translated text changes length (+35% for German, −50% for CJK) — layouts flex, no fixed-width
  buttons sized to English.

## RTL

- Set **`dir="rtl"`** on `<html>` for RTL locales — unlike native platforms this is one attribute,
  no restart.
- Use **CSS logical properties** (`margin-inline-start`, `padding-inline-end`, `inset-inline`) and
  logical flex/grid — they mirror automatically. `left`/`right` properties don't.
- Mirror directional icons (back arrows, chevrons); don't mirror universal ones (play, clocks).

## Anti-patterns

- `"Hello " + name` concatenation; hand-rolled plural branches.
- `marginLeft`/`textAlign: left` for directional layout instead of logical properties.
- Bundling all locale catalogs into the main chunk.
- Forgetting `<html lang>` (a11y and SEO both suffer silently).
