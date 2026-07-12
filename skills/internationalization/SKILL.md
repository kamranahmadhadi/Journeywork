---
name: internationalization
description: Internationalization and localization for any app — string resources, pluralization, date/number formatting, and RTL. Use when supporting multiple languages or locales, or when text/dates must adapt to the user. Consult before hardcoding any user-facing string.
---

# Internationalization (i18n)

## Stack

Use the platform's standard string-resource/message-catalog system (resource files, message
catalogs, i18n libraries) with one catalog per locale. Format dates, numbers, and currency with the
platform's locale-aware formatters (Intl on web, the stdlib/date library elsewhere) — never
hand-format.

## Standards (why: scalable, correct localization)

- No hardcoded user-facing strings — everything goes through a resource key, even in the first
  locale.
- Use **ICU plurals** and **placeholders**; never concatenate translated fragments to build
  sentences (word order and grammar differ across languages).
- Keep keys stable and namespaced; one resource file per locale.
- **RTL**: use logical `start`/`end` properties (not left/right), let the framework mirror layout,
  and mirror directional icons; test with an RTL locale (Arabic/Hebrew).

## Anti-patterns

- String concatenation to build sentences (breaks grammar/word order).
- Hardcoded date/number formats instead of locale-aware formatting.
- Forgetting RTL mirroring for icons/layout.

## Checklist

- [ ] All strings via resource keys
- [ ] ICU plurals + placeholders
- [ ] Locale-aware date/number formatting
- [ ] RTL verified

## Stack-specific notes

Everything above applies to any stack. Before localizing, check
`tech/<stack>/internationalization.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/internationalization.md`) and read it if it exists — it holds the stack's
resource system specifics. Add new stack-specific lessons there, not here.
