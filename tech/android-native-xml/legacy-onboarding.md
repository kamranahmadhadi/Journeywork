# Legacy Onboarding (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/legacy-onboarding/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Audit the build chain first

Before touching UI code, pin down the compatibility chain, because everything else is blocked on it:
**AGP ↔ Gradle ↔ Kotlin ↔ JDK** must all be mutually compatible (each AGP release requires a minimum
Gradle and a JDK; the Kotlin plugin must match the Kotlin stdlib on the classpath). Read the AGP
release notes' compatibility table, then move versions into the **version catalog**
(`gradle/libs.versions.toml`) so they stop drifting. Note `compileSdk`/`targetSdk`/`minSdk` and flag
any `targetSdk` bump as its own reviewed task. Only then start the code migrations below, smallest
blast radius first.

## View binding & findViewById

- Kill **`kotlinx.android.synthetic`** (removed from Kotlin) and scattered **`findViewById`**. Turn on
  `buildFeatures { viewBinding = true }` and route every view access through the generated `…Binding`.
- Migrate screen by screen; a synthetic import and its `import kotlinx.android.synthetic.*` line map
  cleanly to `binding.someView`. Null out the binding in `Fragment.onDestroyView`.

## Architecture & async migrations

- **Multi-Activity → single-Activity + Navigation Component**: fold screen-per-Activity flows into
  Fragments under one `NavHostFragment`, convert `Intent` extras to Safe Args, and delete the manual
  `startActivity` plumbing incrementally (keep both worlds running behind the nav graph during the move).
- **Legacy async → coroutines/Flow**: replace `AsyncTask` (removed), `Loader`s, ad-hoc `Thread`/`Handler`,
  and RxJava chains with `viewModelScope` coroutines and `Flow`. Bridge RxJava during transition with
  `kotlinx-coroutines-rx*` rather than a big-bang rewrite.
- **Break up God Activities/Fragments**: pull business logic out into a **ViewModel**, hoist state to
  `StateFlow`/`LiveData`, and split monster layouts so each Fragment owns one screen concern.

## Support Library, theme & AndroidX

- Finish the **Support Library → AndroidX** migration (`android.support.*` → `androidx.*`). Once no
  dependency still ships old support artifacts, **remove `android.enableJetifier`** from
  `gradle.properties` to speed builds — verify with a dependency report first.
- Migrate the theme to **Material 3** (`Theme.Material3.*`), replacing `AppCompat`/`MaterialComponents`
  parents, `?android:attr/…` with `?attr/…` theme attributes, and hardcoded colors with theme roles.

## Optional: incremental View → Compose

This stack **stays on Views** — Compose is not required. If and when the team chooses to adopt it, do
so incrementally by dropping a **`ComposeView`** into an existing XML layout or Fragment and calling
`setContent { }` (pick a `ViewCompositionStrategy` tied to the view lifecycle). Interop runs both ways,
so there is no forced rewrite; convert a leaf screen first and leave the rest on Views.

## Anti-patterns

- Bumping AGP/Kotlin/Gradle independently until the build breaks, instead of moving as a compatible set.
- A single "convert everything to ViewBinding/coroutines" mega-PR instead of screen-by-screen migration.
- Leaving `enableJetifier = true` after all support-library deps are gone (silent build-speed tax).
- Treating an optional View → Compose move as mandatory, or rewriting whole flows instead of one leaf.

## Checklist

- [ ] AGP ↔ Gradle ↔ Kotlin ↔ JDK compatibility verified; versions in the catalog; `targetSdk` bumps scoped
- [ ] `kotlinx.android.synthetic`/`findViewById` replaced by ViewBinding; multi-Activity folded into Navigation
- [ ] `AsyncTask`/Loaders/RxJava/raw threads migrated to coroutines/Flow; God screens split into ViewModels
- [ ] AndroidX complete + Jetifier removed; theme on Material 3; any Compose adoption is incremental via `ComposeView`
