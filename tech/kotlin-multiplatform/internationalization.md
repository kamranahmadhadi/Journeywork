
# Internationalization (i18n)

> **Kotlin Multiplatform (Compose) supplement** to `skills/internationalization/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

- **Compose Multiplatform resources** (`org.jetbrains.compose.resources`): place `strings.xml` under `commonMain/composeResources/values/` (+ `values-<lang>/`), read with `stringResource(Res.string.key)`. (`moko-resources` is an alternative if you outgrow it.)
- Format dates/times with **kotlinx-datetime**; format numbers/currency via platform formatters behind `expect`/`actual` (`NSNumberFormatter` on iOS, `NumberFormat` on Android).

## Standards (why: scalable, correct localization)

- No hardcoded user-facing strings — everything goes through a resource key.
- Use ICU plurals (`pluralStringResource`) and placeholders; never concatenate translated fragments.
- Keep keys stable and namespaced; one resource file per locale.
- **RTL**: Compose mirrors layout via `LayoutDirection` — use `start`/`end` (not left/right); test Arabic/Hebrew mirroring (and mirror directional icons).

## Anti-patterns

- String concatenation to build sentences (breaks grammar/word order).
- Hardcoded date/number formats instead of locale-aware formatting.
- Forgetting RTL mirroring for icons/layout.

## Checklist

- [ ] All strings via Compose resource keys
- [ ] ICU plurals + placeholders
- [ ] Locale-aware date/number formatting
- [ ] RTL verified
