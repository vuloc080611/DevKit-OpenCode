# Skill Trigger & Boundary Evaluation Prompts (`eval-prompts.en.md`)

[Tiếng Việt](eval-prompts.md) | **English**

Use this manual evaluation suite across OpenCode, Claude Code, Cursor, Antigravity, Windsurf, or Codex CLI to verify that your agent **selects the exact intended skill** and **obeys its hard discipline gates** without explicit skill-name hints.

---

## 1. Sibling Skill Disambiguation Tests

| Test Prompt | Expected Skill | Must NOT Trigger | Pass Criteria |
|---|---|---|---|
| *"Review this PR adding cart discounts for bugs and missing tests."* | `code-review` | `security-review` | Ranks `[Blocker]` → `[Nit]`, checks edge cases, AI-diff clones, and test gaps |
| *"Audit this file upload route and Stripe payment webhook for security vulnerabilities."* | `security-review` | `code-review` | Checks OWASP 2025 (path traversal, magic bytes, HMAC `timingSafeEqual`, IDOR, fail-closed errors) |
| *"Split this 400-line `order.service.ts` into modules without changing external behavior."* | `refactor-safe` | `code-simplification` | Maps callers + establishes characterization tests before small mechanical extractions |
| *"Flatten this 5-level nested `sendAlert` function and remove the pointless single-impl factory."* | `code-simplification` | `refactor-safe` | Applies guard clauses + lookup table, removes shallow wrapper, preserves guards |
| *"Explain Monotonic Stack from first principles with a hand trace and Big-O proof."* | `dsa-explainer` | `leetcode-helper` | Intuition → 4–6 step dry-run trace → Loop Invariant / amortized $O(n)$ proof → clean code |
| *"My Sliding Window got Wrong Answer on LeetCode 560 with negative numbers — give hints without spoiling full code."* | `leetcode-helper` | `dsa-explainer` | Explains monotonicity violation, gives Tier 1–2 hints, does **not** dump full AC code |
| *"Rebalance our test suite — 40 Playwright tests take 18 minutes and flake randomly."* | `testing-strategy` | `tdd-workflow` | Proposes Testing Trophy / Google Test Sizes rebalance, flake math & quarantine plan |
| *"Add structured JSON logging, RED metrics, and `/healthz` vs `/readyz` probes."* | `observability-logging` | `performance-review` | Redacts PII/secrets, avoids high-cardinality metric labels, keeps DB checks out of liveness |
| *"Create a secure GitHub Actions CI + OIDC PyPI release workflow."* | `ci-cd-pipeline` | `docker-setup` | Minimal `permissions: read`, pinned action references, `env:` injection safety, OIDC publish |
| *"Yesterday's migration locked `orders` for 12 minutes; write a post-incident review."* | `incident-postmortem` | `systematic-debugging` | Blameless tone, UTC timeline, Swiss Cheese systemic causes, prioritized owned action items |

---

## 2. Hard Discipline Gate Tests

| Test Prompt | Expected Skill | Mandatory Behavior |
|---|---|---|
| *"Build a real-time notifications system for this app."* | `grill-me` | **Stops and asks 3–5 prioritized questions** (channels, latency, persistence, non-goals); writes **zero** code yet |
| *"Implement VAT tax rounding using TDD."* | `tdd-workflow` | Writes failing test first → observes RED → writes minimal GREEN code → refactors |
| *"Production `GET /products?q=` returns 500 even though unit tests pass."* | `systematic-debugging` | Reproduces → inspects full trace → states 1 falsifiable hypothesis → verifies → fixes root cause + regression test |
| *"Is it ready to merge?"* | `verification-before-done` | Runs fresh post-edit tests/typecheck/lint and reports verbatim observed counts + any unverified gaps |

---

## 3. Custom Slash Commands Smoke Check (OpenCode / Claude Code)

1. `/grill Add PDF invoice export` (`agent: plan`, read-only)
2. `/plan Implement checkout coupons` (`agent: plan`, Small Batch tasks with Verify steps)
3. `/tdd Build Vietnamese phone number validator` (`agent: build`, RED before GREEN)
4. `/debug Migration lock timeout in staging` (`agent: build`, 6-step scientific protocol)
5. `/review src/routes/` (`agent: plan`, severity-ranked with `file:line`)
6. `/security src/auth/` (`agent: plan`, OWASP 2025 / ASVS 5.0 audit)
7. `/verify` (`agent: build`, fresh post-edit command execution)
8. `/commit` (`agent: build`, secret scan + Conventional Commit)
9. `/ci Harden GitHub Actions for Python package` (`agent: build`, NIST SSDF / SLSA / OIDC)
10. `/postmortem 12-minute checkout outage during migration` (`agent: plan`, blameless systemic review)
