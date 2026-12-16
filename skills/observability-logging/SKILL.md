---
name: observability-logging
description: Use whenever designing structured logging, RED/USE metrics, OpenTelemetry distributed tracing, health/readiness probes, alerts, or SLO error budgets ("logging", "observability", "OpenTelemetry", "metrics", "healthcheck", "monitoring", "theo dõi hệ thống"). Ensures high-signal telemetry with strict PII redaction and zero alert fatigue.
license: MIT
compatibility: opencode, claude-code, cursor, antigravity, windsurf, codex
metadata:
  category: web-backend
  audience: developers
  version: "2.0.0"
  standards: "Google SRE Book (4 Golden Signals & SLOs), Charity Majors Observability Engineering, OpenTelemetry Spec"
---

# Observability & Logging — High-Signal Telemetry Without Noise

Instrument services so engineers can answer *"what broke, for whom, and where?"* in minutes — without leaking PII or drowning on-call teams in noisy alerts.

## When to Use

- Adding structured JSON logging, request correlation IDs, Prometheus/OpenTelemetry metrics, or distributed tracing to a backend/worker.
- Designing `/healthz` (liveness) vs `/readyz` (readiness) probes, SLOs, error budgets, or alerting rules.
- Auditing noisy `console.log` spam or fixing logs that accidentally leak passwords, tokens, or PII.
- **Do NOT use** to profile a single slow SQL query locally (use `performance-review`) or write a post-incident report (use `incident-postmortem`).

## Step-by-Step Workflow

1. **Inspect Existing Runtime & Telemetry Stack**:
   - Check logger library (`pino`, `winston`, `structlog`, `slog`, `SLF4J`), OpenTelemetry SDK, metrics exporter, and deployment platform (Docker, Kubernetes, cloud runtimes).
2. **Design Structured, Correlated Logging (Wide Events)**:
   - Emit machine-parseable **JSON logs** in production with consistent fields: `timestamp` (ISO-8601 UTC), `level`, `service`, `env`, `requestId` / `traceId` / `spanId`, `route`, `statusCode`, `durationMs`, and bounded error metadata.
   - Prefer **one rich canonical log line (wide event)** per request/job completion over 15 fragmented `"entering function X"` debug lines.
   - Enforce a strict **PII & Secret Redaction Allowlist/Denylist** (`Authorization`, `Cookie`, `password`, `token`, `apiKey`, `creditCard`, raw email/SSN where regulated).
3. **Instrument the Four Golden Signals / RED Metrics**:
   - **Rate (Traffic):** Request/job throughput grouped by low-cardinality labels (`method`, `route_template`, `status_class` — NEVER raw `userId` or `requestId` in metric labels!).
   - **Errors:** Explicit 5xx / failed-job rates separated from expected 4xx user validation errors.
   - **Duration (Latency):** Histograms tracking **p50, p95, p99** (never averages alone).
   - **Saturation:** DB connection pool wait, queue depth, worker concurrency, heap/CPU pressure.
4. **Wire Distributed Tracing & Health Probes**:
   - Propagate W3C `traceparent` header across HTTP/queue boundaries (`OpenTelemetry`).
   - Separate **Liveness (`/healthz`)** (process alive, zero external DB calls so DB hiccups don't trigger pod crash-loops!) from **Readiness (`/readyz`)** (DB/cache reachable with short timeout, ready to serve traffic).
5. **Define Actionable SLOs & Symptom-Based Alerts**:
   - Alert on **user-visible symptoms** (error-budget burn rate, p99 > SLA, queue lag growing) paired with a runbook link — avoid paging on transient single-host CPU spikes.

## Anti-Patterns (Do Not)

- **DO NOT** put high-cardinality values (`userId`, `orderId`, raw URL with UUID `/orders/123`) into Prometheus/metric labels (causes instant cardinality explosion / OOM!).
- **DO NOT** check external databases or third-party APIs inside a Kubernetes **liveness** probe (causes cascading restart storms during brief DB failovers).
- **DO NOT** log full `req.headers`, `req.body`, JWT tokens, or DB connection strings unredacted.
- **DO NOT** catch an exception, log `"Something went wrong"`, and drop the stack trace + correlation ID.

## Grounded In (Canonical References)

- **Betsy Beyer et al. (Google)** — *Site Reliability Engineering (SRE Book)* — Four Golden Signals, SLOs & Error Budgets, and symptom-based alerting.
- **Charity Majors, Liz Fong-Jones, George Miranda** — *Observability Engineering* — wide structured events and high-cardinality debugging in logs/traces vs low-cardinality metrics.
- **OpenTelemetry & W3C Trace Context Specification** — vendor-neutral `traceparent` propagation and semantic conventions.

## Reference Files

- For the Wide-Event JSON schema, RED/USE metric label safety rules, and Liveness vs Readiness probe patterns, see [golden-signals-and-otel-guide.md](references/golden-signals-and-otel-guide.md).

## Examples

### Example: Upgrading Express `console.log` to Production Observability
**Input:**
> "API Node.js Express của mình đang toàn `console.log`, khi lỗi trên prod không biết request nào gọi DB nào. Thiết kế logging, health probe và metrics chuẩn giúp mình."

**Output Highlights:**
> 1. **Structured Logger (`pino` + `pino-http`):** Auto-assign `X-Request-Id` / W3C `traceId`, configure `redact: ["req.headers.authorization", "req.headers.cookie", "*.password", "*.token"]`, emit 1 canonical JSON summary line per request (`route`, `statusCode`, `durationMs`, `userIdHash`).
> 2. **Probes:**
>    - `GET /healthz` → returns `200 { status: "ok" }` immediately (no DB call; safe for liveness).
>    - `GET /readyz` → runs `SELECT 1` with `1500ms` timeout; returns `503` if DB unreachable so load balancer drains traffic cleanly.
> 3. **RED Metrics (`/metrics` internal port):** `http_requests_total{method, route, status_class}` and `http_request_duration_seconds` histogram using Express route template (`/api/orders/:id`, never raw UUIDs).
