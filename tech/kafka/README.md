# Apache Kafka — infrastructure supplements

> **Version policy:** versions in this folder are a **dated snapshot** (latest stable / LTS at
> time of writing) — not pins. **Existing project:** the versions in its manifest/lockfile
> always win; match all guidance to what is installed and propose upgrades only via
> `/upgrade-deps`. **New project:** verify the current stable/LTS at setup time (web search /
> the ecosystem's release page) instead of trusting this snapshot. Full policy: `tech/README.md`.

Broker-side Kafka guidance supplementing the generic skills in `skills/`. **This is an
infrastructure folder**: it owns the cluster, topics, and ops. The *client* side lives in each app
stack's `messaging-queues.md` (`tech/node-express/` for the Confluent JS client,
`tech/spring-boot/` for spring-kafka) — read this folder together with the app stack's file.
Install combined: `python3 install.py --stack node-express,kafka` (or `spring-boot,kafka`).

**Baseline: current stable Apache Kafka** — KRaft-only (ZooKeeper removed in 4.0), next-gen
consumer rebalance protocol default, **share groups** (KIP-932 queue semantics) production-ready
since 4.2, tiered storage production-usable, broker cordoning and per-partition size metrics new
in 4.3. *Example, as of July 2026 (illustrative, not a pin): Apache Kafka 4.*

| File | Supplements | Highlights |
|---|---|---|
| foundations.md | project-foundations | KRaft topology, no auto-create, the RF3/min-ISR-2/acks-all durability trio, naming convention |
| messaging-queues.md | messaging-queues | consumer groups vs share groups, partition-count as a one-way door, compaction vs deletion, transactions honesty |
| security.md | security | ships-open warning, TLS+SASL+ACLs as IaC, PII-vs-retention reality, quotas as a control |
| performance.md | performance | lag-trend + under-min-ISR alerting, batching/compression, page-cache economics, tiered storage trade |
| persistence-storage.md | persistence-storage | retention as product decision, tombstones, tiered storage economics, replication-not-fsync durability |
| legacy-onboarding.md | legacy-onboarding | the mandatory 3.9 ZK→KRaft bridge, durability-posture audit, rolling upgrade cadence |
