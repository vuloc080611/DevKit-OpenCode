# HTTP Semantics (RFC 9110), Problem Details (RFC 9457) & API Contracts

Reference guide for `api-designer`, grounded in **RFC 9110 (HTTP Semantics)**, **RFC 9457 (Problem Details for HTTP APIs)**, **OpenAPI 3.1.0**, **Google API Improvement Proposals (AIPs)**, and **Stripe API Design**.

## 1. HTTP Method Safety & Idempotency (RFC 9110)

| Method | Safe (Read-Only)? | Idempotent? | Canonical Status Codes |
|---|---|---|---|
| `GET` / `HEAD` | Yes | Yes | `200`, `304`, `400`, `401`, `403`, `404` |
| `POST` | No | **No** *(use `Idempotency-Key` for retries)* | `201` + `Location`, `200`, `202`, `400`, `409`, `422`, `429` |
| `PUT` | No | Yes (full replace) | `200`, `204`, `409`, `412` (`If-Match`) |
| `PATCH` | No | Not guaranteed (partial update) | `200`, `409`, `412`, `422` |
| `DELETE` | No | Yes (deleting twice stays deleted) | `204`, `200`, `404`, `409` |

## 2. Standard Error Envelope (RFC 9457 — Problem Details)

Use `Content-Type: application/problem+json` with stable machine-readable `type` / `code` values:

```json
{
  "type": "https://api.example.com/problems/order-already-shipped",
  "title": "Order already shipped",
  "status": 409,
  "detail": "Order ord_01J cannot be cancelled after shipment.",
  "instance": "/api/v1/orders/ord_01J/cancellations",
  "code": "ORDER_ALREADY_SHIPPED",
  "requestId": "req_9f82a"
}
```

## 3. Idempotency, Concurrency & Pagination (Stripe & Google AIPs)

- **Idempotency (`Idempotency-Key`):** Persist `(tenant_id, key, request_hash, response_status, response_body)` with 24h TTL. Same key + same payload → replay cached response; same key + *different* payload → `422` / `409 Conflict`.
- **Optimistic Concurrency:** Return strong `ETag` (or `version`) and require `If-Match` on concurrent updates; mismatch returns `412 Precondition Failed`.
- **Cursor Pagination:** Prefer opaque cursor tokens (`cursor`, `limit <= 100`) over deep `OFFSET` (which skips/duplicates items under concurrent inserts and degrades to $O(\text{offset})$ DB scans).
- **Webhook Contracts:** Versioned envelope (`id`, `type`, `occurredAt`, `data`), HMAC-SHA256 signature over raw body + timestamp replay window (`<= 5 min`), and exponential retry with idempotent receivers.
