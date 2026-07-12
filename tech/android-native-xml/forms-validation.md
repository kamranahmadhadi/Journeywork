# Forms & Validation (Kotlin + XML/Views)

> **Android-native (Kotlin + XML/Views) supplement** to `skills/forms-validation/SKILL.md`. Read the generic skill first; this file holds the Android View-system stack choices, APIs, and gotchas. Single-platform Android; UI is the Android View toolkit (XML layouts).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Fields: TextInputLayout + TextInputEditText

Wrap every text field in a Material `TextInputLayout` containing a `TextInputEditText` (not a bare
`EditText` — the wrapper owns the floating label, error, helper, and counter). Set input semantics on
the *inner* field: `android:inputType`, `android:autofillHints`, `android:imeOptions`.

```xml
<com.google.android.material.textfield.TextInputLayout
    android:id="@+id/tilEmail"
    style="@style/Widget.Material3.TextInputLayout.OutlinedBox"
    app:helperTextEnabled="true"
    app:errorEnabled="true">
    <com.google.android.material.textfield.TextInputEditText
        android:id="@+id/etEmail"
        android:inputType="textEmailAddress"
        android:autofillHints="emailAddress"
        android:imeOptions="actionNext" />
</com.google.android.material.textfield.TextInputLayout>
```

Show/clear errors on the **layout**, never the edit text: `til.error = state.emailError` (a `null`
message clears it). Toggle `til.isErrorEnabled` if you don't want the error line reserving vertical
space when idle. Use `til.helperText` for guidance shown in the non-error state. (why: setting
`.error` on the raw `EditText` bypasses the wrapper and mispositions the message.)

## Validation lives in the ViewModel

The Fragment only **renders** error state; validation rules live in the ViewModel or a use case and
are unit-testable without a device. Expose a per-field UI state; the Fragment observes it under
`repeatOnLifecycle` and pushes messages into each `TextInputLayout`.

```kotlin
data class SignInUiState(
    val emailError: String? = null,
    val passwordError: String? = null,
    val submitEnabled: Boolean = false,
)
```

Drive live validation from the field with core-ktx `doAfterTextChanged` (a thin `TextWatcher`); send
the raw text to the ViewModel and let it decide the error — don't compute rules in the watcher.

```kotlin
binding.etEmail.doAfterTextChanged { viewModel.onEmailChanged(it?.toString().orEmpty()) }
```

Gate the submit button off the same state: `binding.btnSubmit.isEnabled = state.submitEnabled`
(why: a single source of truth keeps the button and the field errors from disagreeing). Avoid
error-on-every-keystroke for pristine fields — validate on blur or after first submit, then live.

## Dropdowns, IME, and server errors

For a fixed choice list use an **exposed dropdown**: a `TextInputLayout` with the
`…ExposedDropdownMenu` style wrapping a `MaterialAutoCompleteTextView`, populated via `setSimpleItems`
/ an adapter. It reads as a text field to validation, so the same error plumbing applies.

Wire the keyboard flow with `imeOptions`: `actionNext` to advance, `actionDone` on the last field to
trigger submit via `setOnEditorActionListener` (or `OnEditorAction` handling `EditorInfo.IME_ACTION_DONE`).

Map server-side (HTTP 422) validation back onto fields: have the repository surface a
`field -> message` map, and in the ViewModel fold it into the same `emailError`/`passwordError` state
so the Fragment renders remote and local errors through one path.

## Anti-patterns

- Bare `EditText` (or `.error` on the inner `TextInputEditText`) instead of the `TextInputLayout` wrapper.
- Validation logic inside a `TextWatcher`/Fragment — untestable and duplicated across screens.
- Showing errors on pristine, never-touched fields the moment the screen opens.
- Enabling submit unconditionally, then rejecting in the click handler, instead of gating from state.
- A generic toast for 422s that discards which field the server rejected.

## Checklist

- [ ] Every field is a `TextInputLayout` + `TextInputEditText`; errors set via `til.error`/`isErrorEnabled`
- [ ] Validation rules live in the ViewModel/use case and are unit-tested; Fragment only renders state
- [ ] Submit button enabled purely from UI state; `imeOptions` (`actionNext`/`actionDone`) wired
- [ ] Server 422 errors mapped back onto the specific fields, not shown as a generic toast
