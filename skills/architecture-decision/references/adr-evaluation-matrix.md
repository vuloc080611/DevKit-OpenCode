# ADR Evaluation Matrix & Architecture Characteristics (MADR 4.0 + DDIA)

Reference framework for `architecture-decision`, synthesizing **MADR 4.0**, **Richards & Ford (*Fundamentals of Software Architecture*)**, and **Martin Kleppmann (*Designing Data-Intensive Applications*)**.

## 1. Reversibility Classification (One-Way vs Two-Way Doors)

| Door Type | Examples | Rigor Required |
|---|---|---|
| **Two-Way Door (High Reversibility)** | Internal helper library, HTTP client wrapper behind interface, CSS utility choice | Lightweight ADR; optimize for speed and simplicity. |
| **One-Way Door (Low Reversibility)** | Primary database engine, public API wire format, tenant isolation model, auth token format, distributed consensus/queue | Full MADR with explicit failure-mode analysis, migration exit cost, and **Fitness Functions**. |

## 2. Architecture Characteristics Checklist (Richards & Ford)

Pick the **3–5 top Decision Drivers** (never optimize all 10 simultaneously — every characteristic trades off against another):
- **Operational:** Availability, Fault Tolerance, Recoverability, Observability, Deployability.
- **Structural:** Modularity, Maintainability, Testability, Configurability, Extensibility.
- **Cross-Cutting:** Security, Data Consistency (ACID vs Eventual), Latency (p95/p99), Throughput, Cost/Ops Burden.

## 3. Data-Intensive Trade-Off Probes (Kleppmann, *DDIA*)

When a decision touches persistence, queues, or cross-service sync, answer these four probes explicitly:
1. **Dual-Write Hazard:** Does this design write to two stores (e.g., PostgreSQL + Redis/Kafka) without an **Outbox Pattern** or CDC? If yes, name the inconsistency window.
2. **Consistency & Isolation:** Does the workload require linearizability / serializable transactions (e.g., ledger/inventory), or is eventual consistency acceptable?
3. **Tail Latency & Backpressure:** What happens when a downstream dependency slows down by 10x? Are queues bounded and timeouts explicit?
4. **Operational Ownership:** Who handles upgrades, backups, failover, and schema evolution for each new stateful component added?

## 4. Architecture Fitness Functions (Ford, Parsons, Kua — *Building Evolutionary Architectures*)

Attach at least one concrete **Fitness Function** or **Revisit Trigger** to every accepted ADR so architectural drift is caught early:
- *Automated:* CI lint rule forbidding direct DB imports from UI layer; bundle size budget `< 200 KB gzip`; p99 query latency test `< 100 ms`.
- *Operational Trigger:* *"Revisit `pg-boss` → dedicated broker if queue pickup lag exceeds 5s p95 or sustained volume passes 500 jobs/min."*
