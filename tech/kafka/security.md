# Security (Apache Kafka)

> **Kafka supplement** to `skills/security/SKILL.md`. Read the generic skill first.
> Baseline: current stable Kafka.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## The uncomfortable default: Kafka ships open

A default listener is **PLAINTEXT with no authentication and no authorization** — fine on a
laptop, an incident on a network. Production clusters run all three:

- **Encryption in transit**: TLS on every listener (inter-broker and controller listeners
  included); plaintext listeners simply don't exist outside `docker-compose.yml`.
- **Authentication**: **SASL/SCRAM** (credentials in the cluster, good default),
  **mTLS** (certificate-heavy but strong), or **OAUTHBEARER** against the org IdP. One mechanism,
  documented; every client identity is a named principal, not a shared "app" user.
- **Authorization: ACLs** with `allow.everyone.if.no.acl.found=false`. Least privilege per
  principal: producers get WRITE on their topics, consumers get READ + group access, nobody
  gets `CLUSTER_ACTION` casually. ACLs are IaC alongside topic definitions (foundations.md).

## Data-level concerns (the part ACLs don't cover)

- **PII in topics outlives your intentions**: retention (and tiered storage) means a "deleted"
  user's events persist until retention expires — and compacted topics keep the last value
  per key indefinitely. Minimize PII in events (ids + lookup beats embedded personal data);
  where erasure obligations are real, use tombstones on compacted topics and design retention
  accordingly (crypto-shredding — encrypting per-user and deleting keys — is the heavyweight
  option).
- Payload validation/schema allowlists are client-side duties (app-stack files) — the broker
  stores whatever bytes arrive.
- **Quotas** (produce/fetch byte-rate per principal) are a security control too: one runaway or
  hostile client can't starve the cluster.

## Operational hygiene

- Controller/inter-broker listeners on an internal network, never exposed; management (admin
  client) access behind its own principal + ACLs.
- Credentials (SCRAM passwords, keystores) from the secret manager, rotated; never in compose
  files or app configs committed to git (same rule as every stack).
- Audit: authorizer logs for denied operations; alert on unexpected principals.

## Anti-patterns

- PLAINTEXT listeners or `allow.everyone.if.no.acl.found=true` anywhere near production.
- One shared SASL user for every service ("the app user") — no least privilege, no attribution.
- Embedding full PII in high-retention or compacted topics without an erasure story.
- ACLs managed by hand-run CLI commands nobody recorded (they're config — version them).
