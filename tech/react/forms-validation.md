# Forms & Validation (React, web)

> **React (web) supplement** to `skills/forms-validation/SKILL.md`. Read the generic skill first.
> Baseline: current stable React (form actions are first-class).
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Two good patterns — pick per form

- **React 19 form actions** (default for submit-shaped forms, and the only sensible choice with
  server actions): `<form action={fn}>` + **`useActionState`** for pending/error/result,
  `useFormStatus` in shared submit buttons, `useOptimistic` where the UX warrants. In frameworks
  this progressively enhances — the form posts even before JS loads.
- **react-hook-form + zod** (`zodResolver`) for complex interactive forms: many fields, dynamic
  arrays, cross-field validation, per-keystroke feedback. Native `register` on inputs (no
  Controller ceremony needed on the web); `mode: 'onBlur'`.

Either way **zod is the single source of truth** — the same schema validates client-side, types the
values (`z.infer`), and **revalidates on the server** (a server action/API that trusts client
validation is an open endpoint — see security.md).

## Standards

- Use real form semantics: `<form>`, `<label htmlFor>`, `<button type="submit">` — Enter-to-submit
  and screen-reader wiring come free. A div-with-onClick "form" is a bug factory.
- Accessible errors: the input gets `aria-invalid` and `aria-describedby` pointing at the error
  element; the error container is a live region (`role="alert"` for on-submit failures).
- Disable the submit control on pending (`useFormStatus().pending` / `isSubmitting`); map
  server-side field errors back into the form state (`setError` / the action's returned state).
- Browser autofill is a feature: correct `type=`, `name=`, and `autocomplete=` attributes
  (`email`, `current-password`, `new-password`, `one-time-code`).

## Anti-patterns

- Per-field `useState` + hand-rolled scattered validation.
- Client-only validation with a trusting server.
- Killing autofill/password managers with divs, odd names, or `autocomplete="off"` cargo-culting.
- A spinner with no disabled state — double submits.
