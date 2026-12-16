# Requirements Interrogation Rubric (IEEE 29148 & Cagan Four Risks)

Use this rubric during `grill-me` interviews to surface hidden assumptions before writing code.

## 1. Six Ambiguity Probes (ISO/IEC/IEEE 29148)

IEEE 29148 requires every requirement to be **unambiguous, complete, consistent, verifiable, and feasible**. Scan the user's request for these six red-flag gaps:

| Dimension | Ambiguous Trigger Phrases | Concrete Question Pattern |
|---|---|---|
| **1. Actor & Authorization** | *"users can edit"*, *"admin panel"* | Who exactly can invoke this? Owner only, role-based, or tenant-scoped? What happens for anonymous / unauthorized callers? |
| **2. Data & Invariants** | *"store price"*, *"upload file"*, *"valid email"* | Exact types, bounds, units (minor integer currency vs decimal), uniqueness keys, max payload/file size, and normalization rules? |
| **3. State Transitions** | *"cancel order"*, *"approve request"* | Which prior states allow this transition? Is it idempotent if triggered twice? What side effects must roll back on partial failure? |
| **4. Boundary & Empty States** | *"list items"*, *"search"* | Empty collection, 0 / negative / max-int values, duplicate keys, unicode/whitespace-only strings, >10,000 rows pagination? |
| **5. Non-Functional Constraints (ISO 25010)** | *"fast"*, *"secure"*, *"scalable"* | Target p95 latency, expected concurrency/volume, rate limits, data retention/PII masking, backward compatibility with existing clients? |
| **6. Failure & External Dependencies** | *"send email"*, *"charge Stripe"*, *"call API"* | Timeout threshold, retry/backoff policy, dead-letter or fallback UX when the third-party service is down? |

## 2. Four Product & Engineering Risks (Marty Cagan, *Inspired*)

Before building a non-trivial feature, confirm which risks actually apply:
1. **Value Risk:** Does this solve a real user problem, or is a simpler built-in capability enough?
2. **Usability Risk:** Are error messages, empty states, loading states, and recovery flows clear?
3. **Feasibility Risk:** Does our stack, schema, or latency budget support this without an architectural rewrite?
4. **Viability / Compliance Risk:** Are there privacy (PII), licensing, billing, or security/audit obligations?

## 3. Question Batching Discipline (Gause & Weinberg, *Exploring Requirements*)

- **Inspect the codebase first** — never ask the user about tech stack, ORM, or route prefixes already visible in the repo.
- **Ask at most 3–5 questions per turn**, ranked by *blast radius* (data model & security boundaries first, visual polish last).
- **Attach a `(Recommended)` default** to every binary/trade-off question so the user can reply `"all defaults"` and move fast.
- **Stop grilling** the moment no blocking ambiguity remains; summarize **Scope + Non-Goals + Edge Cases + Acceptance Criteria** and ask for `"Proceed"`.
