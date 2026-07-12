# Performance (Kubernetes)

> **Kubernetes supplement** to `skills/performance/SKILL.md`. Read the generic skill first.
> Baseline: current stable Kubernetes, metrics-server + Prometheus-style observability assumed.
>
> **Versions here are a dated snapshot, not pins.** Existing project → the versions in its
> manifest/lockfile always win; adapt guidance to them. New project → **verify the current
> stable/LTS release at setup time** (web search / the ecosystem's release page) — never
> assume this file is still current. Full policy: `tech/README.md`.

## Requests & limits (the decisions that matter)

- **Requests are the scheduling contract** — set them from measured usage (load test, then p95),
  not guesses. Too low → node overcommit and noisy-neighbor chaos; too high → paying for idle.
- **Memory: limit = request** (the Guaranteed-ish pattern). Memory is incompressible; exceeding
  it means OOMKill — make sure the app runtime respects the cgroup (docker performance file) so
  the app degrades before the kernel kills it.
- **CPU: set requests, be skeptical of limits.** CPU limits cause hard throttling — latency spikes
  that look like app bugs (`container_cpu_cfs_throttled_periods_total` is the tell). Many prod
  setups run CPU requests with no limit; if policy demands limits, set them generously and watch
  throttling.

## Scaling

- **HPA** on CPU/memory for the easy case; on custom metrics (requests-in-flight, queue/consumer
  lag — messaging-queues.md) when load isn't CPU-shaped. `minReplicas ≥ 2` for anything
  user-facing, plus a **PodDisruptionBudget** so voluntary disruptions (node drains, upgrades)
  can't take the service to zero.
- **topologySpreadConstraints** across nodes/zones — three replicas on one node is one replica
  with extra steps.
- Scale-out only helps stateless apps — sessions in Redis, no local state (the app-stack files
  already enforce this; k8s is where it pays off).

## Probes & startup

- Readiness/liveness tuned so slow starts don't flap: use a **startupProbe** for apps with long
  boot (JVM, big caches) instead of stretching liveness thresholds.
- Pod startup time = image pull + boot: small images (docker performance file) and
  `imagePullPolicy: IfNotPresent` with digest pins keep scale-out latency down.

## Observe before tuning (the measure-first rule, cluster edition)

Per-workload dashboards: p95 latency, error rate, restarts/OOMKills, CPU throttling, actual vs
requested usage (right-size from data — VPA in recommend mode is good at this), consumer lag,
event-loop delay (from the app). An OOMKill graph is a memory-request conversation, not a mystery.

## Anti-patterns

- No requests set (scheduler flies blind; evictions get weird).
- Copy-pasted `100m/128Mi` on everything regardless of measurement.
- HPA on CPU for a queue-bound worker (scales on the wrong signal).
- Single replica + no PDB for "production" services; liveness flapping doing the autoscaler's job.
