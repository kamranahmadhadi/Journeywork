
# Forms & Validation (Compose + ViewModel)

> **Kotlin Multiplatform (Compose) supplement** to `skills/forms-validation/SKILL.md`. Read the generic skill first; this file holds the KMP-specific stack choices, APIs, and gotchas. Some examples come from a real KMP project — adapt module/package names to yours.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Pattern (why: one immutable source of truth for fields + errors)

Hold form state in the ViewModel's `UiState`: field values, per-field errors, and a submitting flag.
Validation is **pure functions** returning typed errors — the same functions run on change and on submit.

```kotlin
data class SignInState(
    val email: String = "",
    val password: String = "",
    val errors: Map<Field, String> = emptyMap(),
    val submitting: Boolean = false,
)

fun validateEmail(v: String): String? =
    if (v.matches(EMAIL_REGEX)) null else "Enter a valid email"
```

## Standards

- Drive `OutlinedTextField` from `UiState`; surface errors with `isError` + `supportingText` (accessible).
- Validate on blur/submit; disable the submit button while `submitting` (no double submits).
- Trim/normalize input; never trust client validation alone — the API revalidates.
- Map server-side field errors back into `UiState.errors`. Request bodies are `@Serializable` DTOs.

## Anti-patterns

- Per-field `mutableStateOf` with hand-rolled, scattered validation instead of one `UiState`.
- Validation logic duplicated between "on change" and "on submit".
- Submitting without a pending/disabled state.

## Checklist

- [ ] Field + error state in one immutable UiState
- [ ] Pure validation functions, reused on change + submit
- [ ] Errors shown inline + accessible
- [ ] Submit disabled while pending; server errors mapped to fields
