# Blameless Postmortem & Swiss Cheese Systemic Analysis Guide

Reference guide for `incident-postmortem`, grounded in **Google SRE Book (Ch. 15)**, **John Allspaw (*Blameless Postmortems*)**, and **James Reason (*Swiss Cheese Model*)**.

## 1. Swiss Cheese Defense Layers to Inspect

Severe incidents rarely stem from one bad line of code — trace which defensive layers had holes aligned:
1. **Design / Spec Layer:** Was concurrency, failure mode, or rollback modeled before coding?
2. **Code & Automated Test Layer:** Why did unit/integration tests or linters not catch the defect?
3. **CI / Migration Gate Layer:** Were lock timeouts, schema compatibility checks, or canary rollouts enforced?
4. **Observability & Detection Layer:** Did alerts fire on user symptoms before customers reported the outage?
5. **Mitigation & Recovery Layer:** Could on-call revert or flip a feature flag in < 5 minutes with a clear runbook?

## 2. Turning Weak Action Items into Real Engineering Controls

| Weak / Blame-Focused Action (Reject) | Strong Systemic Engineering Control (Accept) |
|---|---|
| *"Remind developers to check migrations carefully."* | *"Add `squawk` migration linter in CI and enforce `SET lock_timeout = '3s'` in migration runner."* |
| *"Tell team not to push broken env vars."* | *"Add startup schema validation (Zod/Pydantic) failing fast in staging before traffic shifts."* |
| *"Monitor dashboard more closely."* | *"Create burn-rate alert on 5xx > 1% for 5 min linked to rollback runbook."* |
| *"Fix bug in checkout."* | *"Add regression integration test reproducing concurrent coupon redemption + idempotency key constraint."* |

## 3. Core Incident Metrics (Google SRE)

- **TTD (Time to Detect):** Time from incident start until alert/team awareness.
- **TTM (Time to Mitigate):** Time from awareness until customer impact stops (rollback/flag-off/failover).
- **TTR (Time to Resolve):** Time until underlying defect is permanently fixed and verified.
