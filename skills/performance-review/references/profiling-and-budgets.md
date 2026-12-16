# Performance Profiling, USE Method & Core Web Vitals Budgets

Reference playbook for `performance-review`, grounded in **Brendan Gregg (*Systems Performance*, 2nd ed.)**, **Martin Kleppmann (*DDIA*)**, **Google Core Web Vitals (2025–2026)**, and **Markus Winand (*SQL Performance Explained*)**.

## 1. The USE Method for Backend / Infra Bottlenecks (Brendan Gregg)

For every critical resource (CPU, Memory, Disk I/O, Network, DB Connection Pool, Event Loop), inspect three signals before proposing fixes:
- **U — Utilization:** % of time the resource is busy (e.g., 95% single-core CPU in Node.js event loop, 100% DB pool slots active).
- **S — Saturation:** Queue length / extra work waiting (e.g., connection-pool wait time, OS run-queue latency, event-loop lag > 50ms).
- **E — Errors:** Timeout counts, OOM kills, lock wait timeouts, TCP retransmits.

## 2. Core Web Vitals Official Thresholds (p75 — Google 2025–2026)

| Metric | Measures | Good | Needs Improvement | Poor | Primary Levers |
|---|---|---|---|---|---|
| **LCP** (Largest Contentful Paint) | Loading speed | **<= 2.5 s** | 2.5 s – 4.0 s | > 4.0 s | Preload hero image, SSR/streaming, trim render-blocking CSS/JS, CDN |
| **INP** (Interaction to Next Paint) | Responsiveness *(replaced FID)* | **<= 200 ms** | 200 ms – 500 ms | > 500 ms | Break long JS tasks (>50ms), avoid sync layout thrashing, defer non-urgent state updates |
| **CLS** (Cumulative Layout Shift) | Visual stability | **<= 0.1** | 0.1 – 0.25 | > 0.25 | Explicit `width`/`height` or `aspect-ratio`, reserve dynamic banner/skeleton slots, `font-display: swap` |

## 3. Tail Latency & Quantitative Laws (Kleppmann DDIA & Gregg)

- **Measure p50, p95, and p99 — never average alone:** A 1% slow backend call causes **~10% of fan-out requests** calling 10 downstream services to hit tail latency (tail latency amplification).
- **Amdahl's Law:** Optimizing a function that takes 5% of total request time yields at most a 5% overall gain — always profile first and target the dominant component.
- **SQL Query Plan Checks (`EXPLAIN (ANALYZE, BUFFERS)`):** Look for `Seq Scan` on large tables, `Rows Removed by Filter` orders of magnitude larger than returned rows, `Sort Method: external merge Disk`, and N+1 loop queries.
