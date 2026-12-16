# Empirical Code Review Rubric (Google, Microsoft & GitClear 2026)

Reference guide for `code-review`, grounded in **Google Engineering Practices**, **Sadowski et al. (ICSE-SEIP 2018)**, **Bacchelli & Bird (ICSE 2013)**, **Rigby & Bird (ESEC/FSE 2013)**, and **GitClear's "Maintainability Gap" Report (2025–2026)**.

## 1. Empirical Review Findings That Shape This Workflow

| Study / Report | Key Empirical Finding | Operational Rule for Reviewers |
|---|---|---|
| **Rigby & Bird (ESEC/FSE 2013) & SmartBear** | Defect detection rate drops sharply once a diff exceeds **200–400 LOC** or review time passes 60 minutes. | If a PR exceeds ~400 logical LOC across unrelated concerns, flag a `[Major]` structural recommendation to split into smaller batches. |
| **Bacchelli & Bird (ICSE 2013, Microsoft)** | Real reviews catch architectural mismatch, missing edge cases, and knowledge gaps far more effectively than style nits (which linters handle). | Never spend review budget on formatting/import order; focus on correctness, state invariants, contracts, and failure modes. |
| **Sadowski et al. (ICSE-SEIP 2018, Google)** | High-velocity teams enforce clear verdicts, fast actionable comments, and explicit distinction between blocking defects and optional nits. | Label every comment `[Blocker]`, `[Major]`, `[Minor]`, or `[Nit]` and give a concrete patch — never vague *"clean this up"*. |
| **GitClear Report (2025–2026)** | AI-assisted commits show an **81% rise in cloned code blocks**, **70% drop in refactoring**, and up to **9x churn** from "almost-correct" generated logic. | Run the **AI-Diff Audit** below on every non-trivial PR. |

## 2. AI-Diff Audit Checklist (GitClear 2026 Guardrails)

Specifically inspect PRs for recurring AI-generation blind spots:
- [ ] **Copy-Paste Clones:** Did the diff recreate a validator/formatter/client helper that already exists elsewhere in the repo?
- [ ] **Hallucinated / Mismatched Contracts:** Do all imported symbols, library flags, DB columns, and error codes actually exist in this repo's pinned versions?
- [ ] **Fail-Open Exception Swallowing (OWASP A10:2025):** Any `catch {}` or fallback `|| default` silently masking authorization, validation, or persistence failures?
- [ ] **Mock-Tautology Tests:** Do newly added tests exercise real logic, or do they merely assert that a mocked function returns the value the test itself configured?
- [ ] **Unrequested Scope Creep:** Did the change touch unrelated files, weaken existing assertions, or silently loosen lint/type rules (`@ts-ignore`, `# type: ignore`, `eslint-disable`)?
