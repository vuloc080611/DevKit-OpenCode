# Canonical Sources, Textbooks, Standards & Industry Reports

Every skill in **DevKit-OpenCode v2.0** is grounded in established software engineering textbooks, international standards/RFCs, and empirical industry research rather than ad-hoc prompt folklore.

> **Design Note:** We distill actionable heuristics, checklists, and decision matrices from these works into each skill's `SKILL.md` and `references/` directory — never reproducing copyrighted prose verbatim.

---

## 1. Empirical Industry Reports (2024–2026)

| Report / Study | Key Findings Applied in DevKit | Skills Grounded |
|---|---|---|
| **DORA State of DevOps & AI Impact Reports (2024–2026)** | AI amplifies both throughput and instability; enforces **Small Batches**, fast CI feedback, **Deployment Rework Rate** awareness, and post-edit verification to close the ~30% AI trust gap. | `project-planner`, `incremental-implementation`, `verification-before-done`, `ci-cd-pipeline` |
| **GitClear "Maintainability Gap" Reports (2025–2026)** | Across 600M+ lines, AI coding correlated with an **81% rise in cloned code blocks**, **70% drop in refactoring moves**, and up to **9x short-term churn**. Drives our **Search-Before-Write** and **AI-Diff Audit** gates. | `incremental-implementation`, `code-review`, `refactor-safe` |
| **Sadowski et al. (ICSE-SEIP 2018 — Google Code Review)** | Actionable severity triage, concrete patches, and educational code review culture. | `code-review` |
| **Bacchelli & Bird (ICSE 2013 — Microsoft) & Rigby & Bird (ESEC/FSE 2013)** | Defect detection peaks on small batches (<= 200–400 LOC) focused on logic, contracts, and edge cases rather than linter-solvable style nits. | `code-review`, `project-planner` |
| **Nagappan et al. (Microsoft / IBM Empirical TDD Study)** | Teams practicing disciplined test-first development observed 40–90% lower pre-release defect density. | `tdd-workflow` |

---

## 2. International Standards, RFCs & Security Frameworks

| Standard / RFC | Scope & Highlights | Skills Grounded |
|---|---|---|
| **Agent Skills Open Standard (`agentskills.io`)** | Portable `SKILL.md` frontmatter, progressive disclosure (`references/`), and multi-agent path conventions. | All 28 skills, `validate.py`, `devkit_cli` |
| **OWASP Top 10:2025** | A01 (Broken Access Control + SSRF), A02 (Security Misconfiguration #2), **A03 (Software Supply Chain Failures)**, **A10 (Mishandling of Exceptional Conditions / fail-closed)**. | `security-review`, `code-review` |
| **OWASP ASVS 5.0 (2025)** | 17-chapter outcome-based verification standard (JWTs, OAuth/OIDC, Web Frontend, sensitive data classification). | `security-review` |
| **OWASP API Security Top 10 (2023) & OWASP Top 10 for LLM Applications (2025)** | BOLA/IDOR, Mass Assignment, Indirect Prompt Injection (LLM01), and Agentic Tool Authorization boundaries. | `security-review`, `api-designer` |
| **NIST SP 800-218 (SSDF v1.1 / Draft 1.2)** | Secure Software Development Framework (`PW.8` executable testing, `PS`/`PO` build & supply-chain governance). | `security-review`, `verification-before-done`, `ci-cd-pipeline` |
| **SLSA & CIS Benchmarks (Docker + Software Supply Chain)** | Non-root containers, `cap_drop: [ALL]`, BuildKit secret mounts, pinned action SHAs, least-privilege `GITHUB_TOKEN`, OIDC Trusted Publishing. | `docker-setup`, `ci-cd-pipeline` |
| **ISO/IEC/IEEE 29148 & ISO/IEC 25010:2023** | Unambiguous/verifiable requirements engineering and the 9-characteristic Software Product Quality Model. | `grill-me`, `spec-writer`, `assignment-helper` |
| **RFC 9110 & RFC 9457** | HTTP method safety/idempotency, conditional requests (`ETag`/`If-Match`), and `application/problem+json` error envelopes. | `api-designer` |
| **OpenAPI 3.1.0 & Google AIPs / Stripe API Design** | JSON Schema 2020-12 alignment, `Idempotency-Key`, cursor pagination, and signed webhooks. | `api-designer` |
| **W3C WCAG 2.2 (ISO/IEC 40500) & WAI-ARIA APG** | Focus Appearance (2.4.11/2.4.12), Dragging alternative (2.5.7), Target Size ≥ 24×24px (2.5.8), Redundant Entry (3.3.7), widget keyboard contracts. | `frontend-component` |
| **Google Core Web Vitals (2025–2026)** | p75 budgets: **LCP ≤ 2.5s**, **INP ≤ 200ms** (replaced FID), **CLS ≤ 0.1**. | `performance-review`, `frontend-component` |
| **OpenTelemetry & W3C Trace Context** | Vendor-neutral distributed tracing (`traceparent`), wide structured JSON events, low-cardinality metrics. | `observability-logging` |
| **Conventional Commits v1.0.0, SemVer v2.0.0 & Keep a Changelog v1.1.0** | Machine-readable commits, deterministic versioning, and human-centered release notes. | `git-commit`, `changelog-generator` |
| **MADR 4.0, C4 Model, Diátaxis & UML 2.5** | Structured architectural decisions, 4-quadrant documentation separation, and layered diagrams. | `architecture-decision`, `docs-writer`, `readme-generator`, `assignment-helper` |
| **ACM Code of Ethics & IEEE Academic Integrity** | Ethical student mentoring, zero fabricated benchmarks/citations, and verifiable code ownership. | `assignment-helper` |

---

## 3. Canonical Software Engineering & CS Textbooks

| Book / Author | Core Concepts Distilled | Skills Grounded |
|---|---|---|
| **Martin Kleppmann** — *Designing Data-Intensive Applications (DDIA)* | Isolation levels, lost updates, write skew, Transactional Outbox, tail latency amplification, dual-write hazards. | `database-schema`, `architecture-decision`, `performance-review` |
| **Titus Winters, Tom Manshreck, Hyrum Wright** — *Software Engineering at Google* | Hermetic Small/Medium/Large tests, flaky test cost math, code review norms, post-edit verification. | `verification-before-done`, `testing-strategy`, `code-review` |
| **Kent Beck** — *Test-Driven Development: By Example* | Red-Green-Refactor, Fake It, Triangulation, Obvious Implementation. | `tdd-workflow` |
| **Gerard Meszaros** — *xUnit Test Patterns* & **Vladimir Khorikov** — *Unit Testing* | Test Doubles taxonomy (Fake/Stub/Spy/Mock) and the Four Pillars of high-value tests. | `tdd-workflow`, `testing-strategy` |
| **Andreas Zeller** — *Why Programs Fail* & **David Agans** — *Debugging* | Scientific Debugging (TRAFFIC), Infection Chains, Delta Debugging, binary-search fault localization. | `systematic-debugging` |
| **Martin Fowler** — *Refactoring* (2nd ed.) & **Michael Feathers** — *Working Effectively with Legacy Code* | Mechanical refactoring catalog, Two-Hat Rule, Characterization Tests, Legacy Seams, Branch by Abstraction. | `refactor-safe`, `incremental-implementation` |
| **John Ousterhout** — *A Philosophy of Software Design* (2nd ed.) & **Sandi Metz** — *The Wrong Abstraction* | Deep vs Shallow Modules, 3 complexity symptoms, Rule of Three vs premature abstraction. | `code-simplification` |
| **Brendan Gregg** — *Systems Performance* (2nd ed.) | USE Method (Utilization, Saturation, Errors), Flame Graphs, Amdahl's Law. | `performance-review`, `systematic-debugging` |
| **Betsy Beyer et al.** — *Google Site Reliability Engineering (SRE Book)* & **Charity Majors et al.** — *Observability Engineering* | Four Golden Signals, SLOs & Error Budgets, Wide Events, Blameless Postmortems (with Allspaw & Reason's Swiss Cheese Model). | `observability-logging`, `incident-postmortem`, `docs-writer` |
| **Mark Richards & Neal Ford** — *Fundamentals of Software Architecture* | Architecture Characteristics, trade-off matrices, and Fitness Functions. | `architecture-decision` |
| **Karl Wiegers & Joy Beatty** — *Software Requirements* (3rd ed.) & **Marty Cagan** — *Inspired* | Requirements ambiguity checks, Four Product Risks, and clear Non-Goals. | `grill-me`, `spec-writer` |
| **Markus Winand** — *SQL Performance Explained* & **Sadalage & Fowler** — *Refactoring Databases* | B-Tree leftmost-prefix indexing, covering indexes, and zero-downtime Expand-Backfill-Contract migrations. | `database-schema`, `performance-review` |
| **Cormen, Leiserson, Rivest, Stein (CLRS)** — *Introduction to Algorithms* (4th ed.) & **Steven Skiena** — *The Algorithm Design Manual* | Loop Invariants, amortized analysis (Aggregate/Accounting/Potential), and pattern recognition. | `dsa-explainer`, `leetcode-helper` |
| **George Pólya** — *How to Solve It* & **Vygotsky (ZPD)** | 4-step problem-solving heuristic and anti-spoiler progressive scaffolding. | `leetcode-helper` |
