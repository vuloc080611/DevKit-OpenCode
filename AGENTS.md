# AGENTS.md — DevKit Engineering Rules (v2.0)

This repository / workspace uses **DevKit-OpenCode v2.0**, a disciplined **28-skill, 10-command** multi-agent engineering workflow grounded in canonical software engineering textbooks, international standards (OWASP Top 10:2025, ASVS 5.0, NIST SSDF, RFC 9457, WCAG 2.2, Core Web Vitals INP), and empirical industry reports (DORA 2025–2026, GitClear 2025–2026).

Compatible with **OpenCode, Claude Code, Cursor, Antigravity, Windsurf, and Codex CLI** (`agentskills.io`).

## 1. Core Engineering Discipline

1. **Clarify Before Building (`grill-me` → `spec-writer` → `project-planner`)**
   - When requirements are ambiguous, underspecified, or touch critical architecture, ask focused questions before writing code.
   - Break non-trivial work into **Small Batches** (DORA 2025–2026) with explicit acceptance criteria and per-task verification commands.
2. **Search-Before-Write & Test-First (`incremental-implementation`, `tdd-workflow`, `testing-strategy`)**
   - Search existing helpers/modules before writing new utilities to prevent AI-driven code duplication (GitClear 2025–2026).
   - Prefer Red-Green-Refactor: write a failing test first, verify it fails for the expected reason, write minimal code to pass, then refactor.
3. **Evidence-Based Debugging (`systematic-debugging`, `incident-postmortem`)**
   - Never guess or apply random fixes. Reproduce → trace Infection Chain (Defect → Infection → Failure) → state 1 falsifiable hypothesis → verify → fix root cause → add regression test.
4. **Verify Before Claiming Done (`verification-before-done`)**
   - Never claim a task is fixed, complete, or passing unless you ran the relevant test/build/lint commands *after* your final edit and directly observed the output.
   - Report exact commands run and actual results; state clearly what was not verified.
5. **No Hallucinated Facts**
   - Only reference files, symbols, APIs, dependency versions, and command outputs you actually inspected in the workspace or tool output.
6. **Language Matching**
   - Respond in the language the user uses (e.g., Vietnamese or English) while keeping code identifiers, commit tags, and technical terms accurate.

---

## 2. Skill Routing Guide (28 Skills)

Load the matching skill whenever the user's request falls into its domain (see [docs/SOURCES.md](docs/SOURCES.md) for full textbook/standard citations):

### A. Planning & Requirements
- **`grill-me`**: Feature is vague, large, or has unstated edge cases/constraints (IEEE 29148, Cagan Four Risks).
- **`spec-writer`**: Need a crisp PRD, feature spec, ISO/IEC 25010:2023 NFRs, or Given/When/Then acceptance criteria.
- **`project-planner`**: Need a Small-Batch dependency-ordered plan, SPIDR vertical slices, and per-task verification steps.
- **`architecture-decision`**: Choosing between tech stacks, patterns, databases, or structural trade-offs (MADR 4.0 + DDIA + Fitness Functions).

### B. Implementation Discipline
- **`tdd-workflow`**: Implementing features or bug fixes using strict Red-Green-Refactor TDD (Kent Beck, Meszaros, Khorikov).
- **`incremental-implementation`**: Executing multi-step changes in small, safe, Search-Before-Write slices (DORA + GitClear + Fowler seams).
- **`systematic-debugging`**: Investigating bugs, crashes, flaky tests, or regressions via scientific debugging (Zeller & Agans).
- **`verification-before-done`**: Mandatory final post-edit evidence gate (Google SWE Book + NIST SSDF PW.8).

### C. Code Quality, Security & Operations
- **`code-review`**: Multi-dimensional PR/diff review with AI-diff clone/churn checks (Google/Microsoft empirical studies + GitClear 2026).
- **`security-review`**: Auditing auth, authZ/IDOR/SSRF, injection, supply chain, and fail-closed exceptions (OWASP Top 10:2025, ASVS 5.0, LLM 2025, NIST SSDF).
- **`performance-review`**: Measure-first profiling using USE Method, SQL plans, and Core Web Vitals INP/LCP/CLS.
- **`refactor-safe`**: Behavior-preserving structural refactoring with Characterization Tests and Legacy Seams (Fowler 2nd ed. + Feathers).
- **`code-simplification`**: Removing shallow abstractions, deep nesting, and cognitive complexity (Ousterhout + Sandi Metz).
- **`testing-strategy`**: Designing balanced repo-wide test architectures, contract/property-based tests, and flaky test quarantine.
- **`incident-postmortem`**: Writing blameless post-incident reviews with Swiss Cheese systemic analysis and owned action items.

### D. Daily Dev Tools & Automation
- **`git-commit`**: Crafting atomic Conventional Commits v1.0.0 from real staged/working diffs with secret scanning.
- **`changelog-generator`**: Generating Keep a Changelog v1.1.0 & SemVer v2.0.0 release notes from real git history.
- **`readme-generator`**: Writing or updating an accurate `README.md` grounded strictly in the real codebase.
- **`docs-writer`**: Writing Diátaxis-classified docs, docstrings, C4 architecture guides, and SRE runbooks.
- **`ci-cd-pipeline`**: Building fast, supply-chain-hardened GitHub Actions / GitLab CI pipelines (NIST SSDF, CIS, SLSA, OIDC).

### E. Web, Backend & Infrastructure
- **`api-designer`**: Designing REST/GraphQL/webhook contracts following RFC 9110, RFC 9457, OpenAPI 3.1, and Stripe/Google AIPs.
- **`database-schema`**: Modeling normalized tables, query-driven indexes, concurrency defenses, and zero-downtime Postgres migrations.
- **`frontend-component`**: Building WCAG 2.2 AA accessible, INP-responsive, intentional UI components without generic AI slop.
- **`docker-setup`**: Writing CIS-hardened multi-stage `Dockerfile`s, `.dockerignore`, and healthchecked `compose.yaml` stacks.
- **`observability-logging`**: Instrumenting structured wide-event JSON logs, Four Golden Signals/RED metrics, OTel traces, and liveness/readiness probes.

### F. Student & Learning
- **`dsa-explainer`**: Explaining data structures & algorithms with intuition, trace, Loop Invariants, and Big-O proofs (CLRS & Skiena).
- **`leetcode-helper`**: Progressive 4-tier anti-spoiler coding problem hints grounded in Pólya's heuristic and ZPD scaffolding.
- **`assignment-helper`**: Mentoring students ethically on coursework, capstone projects, IMRaD reports, and viva defense (ACM/IEEE integrity).

---

## 3. Repository Conventions

- Skills live in `skills/<skill-name>/SKILL.md` with companion deep references in `skills/<skill-name>/references/*.md`.
- Custom slash commands (10) live in `commands/*.md` (OpenCode & Claude Code).
- Install via `devkit install --agent <opencode|claude|cursor|antigravity|windsurf|codex|all>` or `scripts/install.sh` / `scripts/install.ps1`.
- Run `python scripts/validate.py` and `python -m unittest discover -s tests -v` before committing changes.
- Never bypass failing checks, suppress linter/type errors without cause, or commit secrets/credentials.
