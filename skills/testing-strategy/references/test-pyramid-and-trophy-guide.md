# Test Layer Selection Matrix, Hermetic Sizes & Property-Based Testing

Reference guide for `testing-strategy`, grounded in **Google SWE Book (Ch. 11–14)**, **Testing Trophy (Kent C. Dodds)**, **Test Pyramid (Mike Cohn)**, and **Property-Based Testing (Claessen & Hughes)**.

## 1. Google Test Sizes & Layer Mapping

| Test Size / Layer | Allowed Scope | Forbidden Dependencies | Target Runtime | Best For |
|---|---|---|---|---|
| **Static** | Typechecker, linter, schema validator | Runtime execution | < 20 s | Syntax, nullability, API schema drift |
| **Small (Unit)** | Single process/thread, pure logic, in-memory fakes | Network, real DB, wall-clock sleep, real filesystem outside `tmp_path` | < 10 ms / test | Pricing math, parsers, state machines, RBAC rules |
| **Medium (Integration)** | Localhost server, ephemeral DB/SQLite/Testcontainer | External internet, third-party SaaS APIs | 50–500 ms / test | SQL constraints, migrations, HTTP routes, middleware, authZ |
| **Contract / Property** | Boundary schemas or randomized invariant generators | Unseeded non-determinism | 100 ms – 2 s | OpenAPI/GraphQL parity, round-trip encode/decode, ledger invariants |
| **Large (E2E)** | Full browser + real built app | Fragile CSS selectors, fixed `sleep()` | 5–30 s / flow | 3–8 critical revenue/login journeys only |

## 2. Why Flaky Tests Destroy Engineering Velocity (Google SWE Book)

If each test has just a 1% flake probability ($p = 0.01$):
- Suite of 50 tests: $1 - 0.99^{50} \approx \mathbf{39.5\%}$ of CI runs fail falsely.
- Suite of 100 tests: $1 - 0.99^{100} \approx \mathbf{63.4\%}$ of CI runs fail falsely.

**Top 4 Flake Causes & Deterministic Fixes:**
1. **Wall-clock / `setTimeout` races** → Inject fake clocks or poll condition with explicit timeout.
2. **Shared DB / global singleton state** → Roll back a per-test transaction or use unique `tmp_path` + tenant ID per test.
3. **Port collisions in parallel workers** → Bind port `0` (ephemeral OS-assigned port).
4. **Live third-party network calls** → Record/stub HTTP boundary at the transport layer (`msw`, `responses`, local mock server).

## 3. High-ROI Property-Based Testing Invariants

Instead of hand-picking 3 examples, assert properties that must hold for **all** valid generated inputs:
- **Round-trip:** `decode(encode(x)) == x`
- **Idempotence:** `normalize(normalize(x)) == normalize(x)` or retrying an `Idempotency-Key` yields identical state
- **Conservation / Bounds:** `0 <= discount(subtotal, pct) <= subtotal` and `sum(line_items) == order_total`
- **Oracle comparison:** Optimized $O(n)$ algorithm matches simple $O(n^2)$ reference implementation on 500 random inputs.
