# Internationalization (React Native)

> **React Native supplement** to `skills/internationalization/SKILL.md`. Read the generic skill
> first. Baseline: current stable React Native, Hermes V1.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **i18next + react-i18next** (or **Lingui** if you prefer compile-time extraction) with one JSON
  catalog per locale.
- Detect the device locale with **expo-localization** or **react-native-localize**; follow live
  locale changes, don't read once and cache forever.
- **Hermes ships full `Intl`** — use `Intl.DateTimeFormat`, `Intl.NumberFormat`,
  `Intl.PluralRules`, `Intl.RelativeTimeFormat` directly. No moment/dayjs-locale bundles, no
  polyfills; that advice is from the pre-Hermes-Intl era and just adds bundle weight.

## Standards

- Every user-facing string through `t('key')` from day one — retrofitting extraction is the
  expensive part. Namespaced keys (`profile.edit.title`).
- ICU plurals/placeholders via the i18next ICU plugin (or Lingui's built-in ICU): one message with
  `{count, plural, …}`, never string concatenation or manual `count === 1` branches.
- Format all dates/numbers/currency via `Intl` with the active locale — never hand-assembled.

## RTL

- `I18nManager`: RN mirrors `flexDirection: 'row'`, `start`/`end` styles, and text alignment
  automatically when RTL is active. Use `marginStart`/`paddingEnd` (never left/right for
  directional layout) and mirror directional icons.
- **Gotcha**: `I18nManager.forceRTL()`/`allowRTL()` take effect only after an app **restart** — a
  language switch to/from an RTL locale needs a restart prompt (or expo-updates reload).
- Test with Arabic/Hebrew pseudo-locale early; retrofitting RTL is painful.

## Anti-patterns

- `"Hello " + name` concatenation (grammar breaks in translation).
- `marginLeft`/`textAlign: 'left'` for directional layout.
- Bundling moment + all locales (megabytes for what `Intl` does free).
