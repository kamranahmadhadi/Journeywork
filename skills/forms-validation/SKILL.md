---
name: forms-validation
description: Forms and validation for any app — one source of truth for field values and errors, pure validation functions, and typed submission. Use when building any form, validating input, or handling submission. Consult whenever a screen collects user input.
---

# Forms & Validation

## Pattern (why: one immutable source of truth for fields + errors)

Hold form state in one place — the screen's state holder (or the stack's standard form library):
field values, per-field errors, and a submitting flag. Validation is **pure functions** returning
typed errors — the same functions run on change/blur and on submit, so the two paths can't drift.

```
FormState:
  fields:      { email: "", password: "" }
  errors:      { email?: "Enter a valid email" }
  submitting:  false

validateEmail(value) -> error | null   // pure, reused on change and on submit
```

If the ecosystem has a standard forms + schema-validation pairing (e.g. react-hook-form + zod),
prefer it over hand-rolling — the schema then doubles as the submit DTO's validation.

## Standards

- Surface errors inline next to the field, accessibly (associated label/description, error state
  announced to assistive tech).
- Validate on blur/submit; disable the submit control while `submitting` (no double submits).
- Trim/normalize input; never trust client validation alone — the API revalidates.
- Map server-side field errors back into the form's error state. Request bodies are typed DTOs.

## Anti-patterns

- Per-field ad-hoc state with hand-rolled, scattered validation instead of one form state.
- Validation logic duplicated between "on change" and "on submit".
- Submitting without a pending/disabled state.

## Checklist

- [ ] Field + error state in one source of truth
- [ ] Pure validation functions, reused on change + submit
- [ ] Errors shown inline + accessible
- [ ] Submit disabled while pending; server errors mapped to fields

## Stack-specific notes

Everything above applies to any stack. Before building a form, check
`tech/<stack>/forms-validation.md` in this same `.claude` directory (e.g.
`tech/kotlin-multiplatform/forms-validation.md`) and read it if it exists — it holds the stack's
form APIs and gotchas. Add new stack-specific lessons there, not here.
