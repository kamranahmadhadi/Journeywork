# Forms & Validation (React Native)

> **React Native supplement** to `skills/forms-validation/SKILL.md`. Read the generic skill first.
> Baseline: current stable React Native.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Stack

**react-hook-form + zod** (`zodResolver`). The zod schema is the single source of truth: it
validates the form, types the values (`z.infer`), and doubles as the request DTO's validation.
RN inputs aren't DOM inputs, so wire them with `Controller`:

```tsx
<Controller
  control={control}
  name="email"
  render={({ field: { onChange, onBlur, value }, fieldState: { error } }) => (
    <AppTextField
      value={value}
      onChangeText={onChange}
      onBlur={onBlur}
      error={error?.message}
      autoCapitalize="none"
      keyboardType="email-address"
      textContentType="emailAddress"  // iOS autofill
    />
  )}
/>
```

## Standards

- Validate on blur + submit (`mode: 'onBlur'`); disable the submit button on `formState.isSubmitting`.
- Map server-side field errors back with `setError('field', { message })`.
- Error text is linked to the field accessibly: set `accessibilityLabel`/`accessibilityHint` on the
  input to include the error, or announce via `AccessibilityInfo.announceForAccessibility`.
- Set the platform input hints every time: `keyboardType`, `autoComplete` (Android),
  `textContentType` (iOS autofill/password manager), `secureTextEntry` for passwords.

## Keyboard handling (the RN-specific pain)

- `KeyboardAvoidingView` (0.86 fixed its edge-to-edge and keyboard-switch behavior) for simple
  screens — `behavior="padding"` on iOS, `undefined`/`height` on Android.
- For real forms use **react-native-keyboard-controller** — consistent cross-platform behavior,
  aware of keyboard height changes — inside a scrollable container so focused fields scroll into view.

## Anti-patterns

- Per-field `useState` + hand-rolled validation scattered through the component.
- A submit button that stays enabled while a request is in flight (double submits).
- Forgetting `autoCapitalize="none"` on email/username fields (Android's default capitalizes).
