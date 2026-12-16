# Golden Signals, Wide Events & OpenTelemetry Reference

Reference guide for `observability-logging`, grounded in **Google SRE Book**, **Charity Majors et al. (*Observability Engineering*)**, and **OpenTelemetry / W3C Trace Context**.

## 1. Metrics vs Logs vs Traces — Cardinality Rules

| Signal | Cardinality Budget | Put Here | NEVER Put Here |
|---|---|---|---|
| **Metrics (Prometheus / OTel)** | **Strictly LOW** (< 100 label combinations per metric) | `service`, `method`, `route_template`, `status_class`, `queue_name` | `userId`, `requestId`, `email`, raw URL `/orders/9f82a`, error message string |
| **Structured Logs (Wide Events)** | **High** (searchable JSON fields) | `traceId`, `requestId`, `route`, `durationMs`, `dbQueryCount`, `errorCode`, hashed/internal `tenantId` | Passwords, JWTs, `Authorization` headers, API keys, raw credit cards |
| **Distributed Traces (OTel Spans)** | **High** (sampled across hops) | Cross-service RPC spans, SQL query template, retry attempt count, external HTTP timings | Huge request/response bodies or unredacted PII |

## 2. Canonical Wide-Event Log Schema (1 Line per Request / Job)

```json
{
  "timestamp": "2026-12-16T10:15:22.418Z",
  "level": "error",
  "service": "orders-api",
  "env": "production",
  "traceId": "4bf92f3577b34da6a3ce929d0e0e4736",
  "requestId": "req_01J9XYZ",
  "method": "POST",
  "route": "/api/v1/orders",
  "statusCode": 502,
  "durationMs": 3042,
  "dbQueries": 3,
  "errorCode": "PAYMENT_UPSTREAM_TIMEOUT",
  "upstream": "stripe"
}
```

## 3. Liveness (`/healthz`) vs Readiness (`/readyz`) Probe Contract

- **`/healthz` (Liveness):** Answers *"Is the process wedged/deadlocked?"* Must execute in `< 50ms` in-process with **zero** downstream DB/Redis/third-party calls.
- **`/readyz` (Readiness):** Answers *"Should the load balancer send traffic to this instance?"* Verifies required dependencies (DB pool, cache) with strict short timeouts (`1–2s`) and fails gracefully with `503 Service Unavailable`.

## 4. SLO & Burn-Rate Alerting Starter (Google SRE)

- **Availability SLO example:** `99.9%` of valid HTTP requests succeed (`status < 500`) over a 30-day rolling window → **Error Budget = 43.2 minutes** of full outage per month.
- **Latency SLO example:** `99%` of `GET /api/v1/orders` requests complete in `< 300ms`.
- Page humans **only** on fast error-budget burn (e.g., consuming >2% of monthly error budget within 1 hour); route slow/non-urgent trends to a daily ticket queue.
