---
name: testing-strategy
description: Use whenever designing a repository-wide test architecture, deciding unit vs integration vs E2E balance, introducing contract or property-based tests, or quarantining flaky tests ("chiến lược test", "testing strategy", "test pyramid", "testing trophy", "flaky test suite"). For writing a single feature via strict Red-Green-Refactor, use tdd-workflow.
license: MIT
compatibility: opencode, claude-code, cursor, antigravity, windsurf, codex
metadata:
  category: quality
  audience: developers
  version: "2.0.0"
  standards: "Testing Trophy (Kent C. Dodds), Test Pyramid (Mike Cohn), Google SWE Book Test Sizes, Property-Based Testing"
---

# Testing Strategy — High-Confidence, Low-Flake Test Architecture

Design a balanced, fast, hermetic test suite that maximizes defect detection per minute of CI runtime rather than chasing vanity line-coverage percentages.

## When to Use

- Bootstrapping or overhauling a project's test suite across unit, integration, contract, property-based, and E2E layers.
- Diagnosing a slow, brittle, or flaky CI test suite that developers ignore or re-run blindly.
- Deciding *which* test layer should verify a feature (e.g., API + real Postgres container vs unit test vs Playwright E2E).
- **Do NOT use** for step-by-step Red-Green-Refactor on one function (use `tdd-workflow`) or single-bug investigation (use `systematic-debugging`).

## Step-by-Step Workflow

1. **Audit Current Test Landscape & Risk Hotspots**:
   - Inspect existing test runners, CI duration, skipped/flaky tests, coverage blind spots, and highest-risk business flows (auth, payments, state transitions, parsers, migrations).
2. **Choose the Right Layer Mix (Testing Trophy / Google Test Sizes)**:
   - **Static Analysis (Base):** Strict TypeScript / `mypy --strict` / linter eliminates entire classes of typo & type bugs instantaneously.
   - **Small / Unit Tests:** Fast (<10ms), hermetic tests for pure business rules, parsers, state machines, and boundary values (zero network/clock flakiness).
   - **Medium / Integration Tests (Highest ROI):** Test real route handlers, serializers, DB constraints, and transactions against an ephemeral DB/SQLite/Testcontainer — avoid over-mocking your own repository layer.
   - **Contract & Property-Based Tests:** Add schema/OpenAPI contract checks at service boundaries and property-based tests (`Hypothesis` / `fast-check`) for parsers, encoders, and financial invariants.
   - **Large / E2E Tests (Surgical Only):** Keep 3–8 high-value end-to-end journeys covering critical user revenue/auth flows; never duplicate every edge case in Playwright/Cypress.
3. **Design Hermetic Isolation & Determinism**:
   - Eliminate shared mutable DB state, real wall-clock `sleep()`, random unseeded values, and live external third-party calls.
   - Inject clocks, use per-test isolated transactions/temp dirs, and seed property-based generators for 100% reproducibility.
4. **Establish Flaky Test Governance**:
   - Never normalize clicking "Re-run failed jobs". Quarantine proven flakes with a linked bug ticket, isolate timing/ordering root cause, and fix or remove them promptly.
5. **Deliver Actionable Test Matrix & CI Split**:
   - Map each critical domain flow to its exact test layer, tool, target runtime budget, and CI trigger (PR gate vs nightly).

## Anti-Patterns (Do Not)

- **DO NOT** chase 100% line coverage with shallow mock tests that break on every refactor and catch zero bugs.
- **DO NOT** build an "Ice-Cream Cone" (500 slow flaky browser E2E tests and 10 unit tests).
- **DO NOT** use arbitrary `sleep(2000)` waits instead of deterministic polling, fake timers, or event hooks.
- **DO NOT** ignore flaky tests — a 2% per-test flake rate across 50 tests yields a **64% CI failure rate**.

## Grounded In (Canonical References)

- **Kent C. Dodds** — *The Testing Trophy* — prioritizing integration tests and static types for real-world confidence.
- **Mike Cohn** — *Succeeding with Agile* (*Test Pyramid*) — fast, cheap lower layers protecting sparse E2E suites.
- **Titus Winters, Tom Manshreck, Hyrum Wright** — *Software Engineering at Google* (Ch. 11–14) — Small/Medium/Large hermetic test sizes and flaky test cost math.
- **Koen Claessen & John Hughes** — *QuickCheck / Property-Based Testing* — verifying algebraic & boundary invariants across generated inputs.

## Reference Files

- For the Test Layer Selection Matrix, Flake Cost Math, and Property-Based Testing examples, see [test-pyramid-and-trophy-guide.md](references/test-pyramid-and-trophy-guide.md).

## Examples

### Example: Designing a Test Strategy for an E-Commerce API + React SPA
**Input:**
> "Dự án Next.js + Express + PostgreSQL đang có 40 test Playwright chạy mất 18 phút và hay fail ngẫu nhiên, nhưng bug tính tiền vẫn lọt lên prod. Thiết kế lại chiến lược test giúp tôi."

**Output Highlights:**
> 1. **Root Diagnosis:** Classic *Ice-Cream Cone* anti-pattern — business pricing/tax logic and API validation were only tested via slow, flaky browser flows.
> 2. **Rebalanced Test Architecture (Target PR CI < 3 min):**
>    - **Static Layer (`tsc --noEmit` + ESLint):** Runs in ~15s on every PR.
>    - **Unit + Property-Based (`vitest` + `fast-check`, ~5s):** Lock down discount/tax rounding, minor-unit integer invariants (`total >= 0`), and coupon rules across 1,000 generated cart inputs.
>    - **Integration (`vitest` + ephemeral PostgreSQL container, ~45s):** Real `POST /api/orders` transaction tests covering concurrency (`Promise.all` last-slot stock/coupon claim), auth/IDOR `403`, and RFC 9457 error responses.
>    - **Surgical E2E (Playwright, 5 journeys, ~90s):** Login → Search → Add to Cart → Checkout → Order History, using deterministic API seeding and zero fixed `waitForTimeout()`.
> 3. **Flake Quarantine Plan:** Move non-critical flaky Playwright specs out of the PR gate until converted to fast integration tests.
