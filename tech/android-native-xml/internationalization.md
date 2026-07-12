# Internationalization (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/internationalization/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Strings live in resources, referenced by id

Every user-facing string goes in `res/values/strings.xml`; translations in `values-<lang>/` (e.g. `values-es/`, `values-fr/`). Reference them as **`@string/greeting`** on a `TextView` (`android:text="@string/greeting"`) in layout XML, and read them in code with **`getString(R.string.greeting, name)`** / `context.getString(...)` — the format args map to `%1$s`/`%2$d` placeholders. Never concatenate translated fragments in code; word order differs by language, so pass full templated strings.

## Plurals, not `if (n == 1)`

Use `<plurals>` and read with **`resources.getQuantityString(R.plurals.items, count, count)`**. Provide every category the language needs (`zero`/`one`/`two`/`few`/`many`/`other`) — English uses only `one`/`other`, but many locales need more, and hand-rolled pluralization breaks them.

## Per-app language

Let users pick a language independent of the system. Declare `res/xml/locales_config.xml` listing supported locales and reference it from `<application android:localeConfig="@xml/locales_config">`. Apply a choice with `AppCompatDelegate.setApplicationLocales(LocaleListCompat.forLanguageTags("fr"))` — AppCompat backports it below the platform's per-app languages (Android 13 / API 33), where it surfaces the choice in system Settings. Requires an `AppCompatActivity`.

## RTL comes for free if you use `start`/`end`

Set `android:supportsRtl="true"` in the manifest. Use direction-aware attributes — `paddingStart`/`paddingEnd`, `layout_marginStart`/`layout_marginEnd`, `drawableStart`/`drawableEnd`, `layout_gravity="start"` — never `left`/`right`. Set **`android:autoMirrored="true"`** on directional drawables (back arrows) so they flip in RTL. Test with pseudolocale `ar-XB` or Developer Options → Force RTL.

## Format numbers, dates, currency by locale

Never format by hand. Use `java.time` with a locale-aware `DateTimeFormatter.ofLocalizedDate(FormatStyle.MEDIUM)`, and `android.icu.text.NumberFormat`/`DecimalFormat` (ICU) for numbers and `getCurrencyInstance()` for money. These honor the user's locale for digits, separators, and ordering.

## Keep non-translatable strings out of translators' hands

Mark constants, keys, and brand names `translatable="false"` in `strings.xml`. Turn on **pseudolocales** (`android:pseudoLocalesEnabled` in the debug build type) and run in `en-XA` (accented, ~30% longer, to catch truncation and hardcoded strings) and `ar-XB` (RTL). Android Lint's `MissingTranslation`/`HardcodedText` flags gaps.

## Anti-patterns

- Hardcoded UI text in layouts/Kotlin instead of `@string/…`/`strings.xml` (invisible to translation and Lint's `HardcodedText`).
- Building sentences by string concatenation; assuming English word order.
- `if (count == 1) "item" else "items"` instead of `<plurals>` / `getQuantityString`.
- `left`/`right` paddings/margins/gravity that don't mirror in RTL; missing `supportsRtl`.
- Formatting dates/numbers/currency with manual `String.format` and no locale.

## Checklist

- [ ] All user-facing text in `strings.xml` via `@string/…`/`getString`; counts via `<plurals>` + `getQuantityString`
- [ ] Per-app language wired: `locales_config.xml` + `setApplicationLocales` (AppCompat)
- [ ] `supportsRtl="true"`; `start`/`end` + `autoMirrored` used throughout; verified in an RTL pseudolocale
- [ ] Dates/numbers/currency formatted via `java.time`/ICU; non-translatables marked
