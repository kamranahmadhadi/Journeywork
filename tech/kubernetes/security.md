# Security (Kubernetes)

> **Kubernetes supplement** to `skills/security/SKILL.md`. Read the generic skill first — and
> `tech/docker/security.md` for the image side (non-root, digests, scanning), which this assumes.
> Baseline: current stable Kubernetes, Pod Security Standards.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Workload hardening (make the pod spec say it)

- Enforce the **Pod Security Standards `restricted` profile** per namespace (pod-security
  admission labels): `runAsNonRoot`, no privilege escalation, all capabilities dropped, seccomp
  runtime default. The image is already non-root (docker file) — the pod spec makes it a contract.
- `readOnlyRootFilesystem: true` + explicit `emptyDir` mounts for scratch paths.
- **Don't mount the ServiceAccount token** unless the pod calls the k8s API
  (`automountServiceAccountToken: false` by default) — a stolen default token is a cluster
  foothold.

## Secrets

- k8s `Secret` objects are base64, not encryption — enable **encryption at rest** on the cluster
  and RBAC-restrict who can read them. Treat `kubectl get secret -o yaml` access as production
  secret access, because it is.
- Source of truth belongs in a real secret manager, synced in via **External Secrets Operator**
  (or sealed-secrets/SOPS for git-carried encrypted values). Secrets in plain git — including the
  GitOps repo — is the classic leak.
- Mount as files or env per the app's config layer; rotate by rolling the Deployment.

## RBAC & network

- **Least-privilege RBAC**: Roles scoped to namespaces; nobody and no CI pipeline holds
  cluster-admin day-to-day. GitOps controllers get exactly the verbs they reconcile with.
- **NetworkPolicies**: default-deny ingress per namespace, then allow the specific flows
  (ingress → app, app → db). A flat cluster network means one compromised pod can reach
  everything, including the Redis with no password "because it's internal".
- Ingress: TLS everywhere (cert-manager), one controlled entry point; internal services get
  `ClusterIP`, not `NodePort`s scattered around.

## Supply chain into the cluster

Admission policy (ValidatingAdmissionPolicy/Kyverno) enforcing: images from your registry only,
by digest, signed (cosign) where you've adopted signing; no `latest`; resource limits present.
The cluster is where image policy becomes enforceable rather than advisory.

## Anti-patterns

- Privileged pods / hostPath mounts / hostNetwork "temporarily".
- Cluster-admin kubeconfigs in CI secrets or on laptops as the norm.
- Secrets in ConfigMaps or committed manifests; no encryption at rest.
- No NetworkPolicies (every pod can reach every port of every other pod).
