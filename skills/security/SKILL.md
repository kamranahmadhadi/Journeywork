---
name: security
description: Application security for any app — secret handling, secure storage, transport security, input validation, and OWASP baseline checks. Use for security reviews, hardening, or anytime sensitive data is handled. Consult before release and when touching auth, storage, or external input.
---

# Security

## Core controls (why: protect users + pass review)

- **Secrets**: never in source, logs, screenshots/snapshots, or the shipped artifact (binary,
  bundle, image). Build-time config carries only non-secrets; user secrets/tokens live in the
  platform's secure storage (see persistence-storage).
- **Transport**: HTTPS/TLS only; consider certificate pinning for high-value APIs on mobile.
- **Storage**: encrypt sensitive local data; tokens in secure storage only.
- **Input**: treat ALL external input as untrusted — deep links, URL/query params, push payloads,
  socket events, webhooks, file uploads. Parse into typed models and validate before use.
- **Logging**: redact tokens/PII; strip verbose logs from release builds.
- **Release hardening**: enable the platform's minification/obfuscation/stripping; verify no
  secrets are readable in the shipped artifact.

## Pre-release OWASP baseline pass

Run the applicable OWASP checklist — **MASVS** for mobile, **ASVS/Top 10** for web/backend — at
basics level: storage, crypto/keys, network, platform interaction (deep links/IPC/redirects), code
quality (no debug flags), resilience (no secrets in the artifact). Report findings by severity;
block release on highs.

## Anti-patterns

- API keys hardcoded in source (extractable from the shipped artifact).
- Logging full requests/responses in production.
- Trusting deep-link/notification/socket/webhook payloads without parsing + validation.

## Checklist

- [ ] No secrets in artifact/logs
- [ ] Tokens in secure storage; HTTPS enforced
- [ ] External input parsed + validated
- [ ] OWASP baseline pass before ship; release hardening on

## Stack-specific notes

Everything above applies to any stack. Before a security pass, check `tech/<stack>/security.md` in
this same `.claude` directory (e.g. `tech/kotlin-multiplatform/security.md`) and read it if it
exists — it holds the stack's hardening mechanics. Add new stack-specific lessons there, not here.
