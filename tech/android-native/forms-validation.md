# Forms & Validation (Compose + ViewModel)

> **Android-native (Kotlin + Jetpack Compose) supplement** to `skills/forms-validation/SKILL.md`. Read the generic skill first; this file holds the Android-specific stack choices, APIs, and gotchas. Single-platform Android — standard AndroidX/Jetpack libraries.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Form state lives in the ViewModel's UiState (why: survives rotation, unit-testable)

Model the whole form as one immutable `UiState`: field **values**, **per-field errors**, and
**`isSubmitting`**. The composable is stateless — it renders state and forwards events. Keep the
`Submit` button's enabled-ness derived from the same state.

```kotlin
data class SignUpUiState(
    val email: String = "", val emailError: String? = null,
    val password: String = "", val passwordError: String? = null,
    val isSubmitting: Boolean = false,
) { val canSubmit get() = emailError == null && passwordError == null && email.isNotBlank() && !isSubmitting }
```

## Validation is a ViewModel/use-case concern, not the composable's

Put the rules in the ViewModel (or a `ValidateEmail`-style use case) so they're testable and reused
across screens — the composable never contains an `if (!email.contains("@"))`. Validate **on blur or
debounced** while typing (validating every keystroke feels hostile) and **always on submit**; a
`snapshotFlow`/`debounce` on the field, or a delayed `validate()` in the handler, keeps it responsive.

## Wiring the field

`OutlinedTextField` (or `TextField`) surfaces errors with **`isError`** + **`supportingText`** —
that pairing is what TalkBack announces, so prefer it over a loose `Text` below the field. Set the
matching `keyboardOptions` (`KeyboardType.Email`, `ImeAction.Next/Done`) and `visualTransformation`
for passwords.

```kotlin
OutlinedTextField(
    value = state.email, onValueChange = vm::onEmailChange,
    isError = state.emailError != null, singleLine = true,
    supportingText = { state.emailError?.let { Text(it) } },
    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Next),
)
```

For a field hoisted **locally** (not in the ViewModel), back it with **`rememberSaveable`** so the
text survives rotation/process death.

## Server-side errors map back onto fields

When the API rejects (e.g. **HTTP 422** with field errors), copy each message into the matching
`*Error` in `UiState` so it renders under the right field — don't drop it into a generic toast.
Map unknown/global failures to a form-level error line. Clear a field's error as the user edits it.

## Anti-patterns

- Validation logic (regex, length checks) written inside the composable instead of the ViewModel/use case.
- Locally-hoisted field text in a bare `remember { mutableStateOf }` — lost on rotation when it should be `rememberSaveable`.
- Leaving `Submit` enabled while invalid or mid-submit, or flagging errors on every keystroke from the first character.
- Swallowing 422 field errors into a toast instead of mapping them onto the offending fields.

## Checklist

- [ ] Form state (values + per-field errors + `isSubmitting`) in ViewModel `UiState`; composable stateless
- [ ] Validation in ViewModel/use case, triggered on blur/debounce and on submit
- [ ] `OutlinedTextField` uses `isError` + `supportingText`; local text uses `rememberSaveable`
- [ ] Submit disabled while invalid/submitting; server (422) errors mapped back onto fields
