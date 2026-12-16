# Vertical Slicing, Small Batches & Risk Planning Guide

Reference playbook for `project-planner`, grounded in DORA empirical delivery research (2024–2026), Mike Cohn's SPIDR slicing, and Steve McConnell's *Software Estimation*.

## 1. Small Batch Discipline (DORA State of DevOps 2024–2026)

DORA research demonstrates that **AI coding tools amplify both throughput and instability**: generating huge multi-file diffs causes review bottlenecks, higher *Change Fail Rate*, and elevated *Deployment Rework Rate*.

| Metric / Guardrail | Healthy Target per Task / Slice | Red Flag (Split Immediately) |
|---|---|---|
| **Diff Size** | 50–300 logical LOC across 1–4 files | > 400–500 LOC or 8+ unrelated files |
| **Verification Scope** | Single runnable test/build command per task | "Write all tests in final task" |
| **Reviewability** | Human/agent can verify end-to-end in < 10 min | Crosses DB, API, UI, and infra in one atomic jump |
| **Rollback Safety** | Revertible commit or feature-flagged boundary | Irreversible destructive migration bundled with UI |

## 2. Five Ways to Slice a Large Feature (SPIDR — Mike Cohn)

When a task feels too big, split along one of five axes:
1. **S — Spike:** Time-boxed proof-of-concept for an unknown library, external API, or query plan before committing production code.
2. **P — Paths:** Implement the primary happy path first, then add secondary branches (e.g., credit card first, wallet/voucher in slice 2).
3. **I — Interfaces:** Start with CLI/API contract or minimal UI before adding rich drag-and-drop or multi-viewport polish.
4. **D — Data:** Handle one clean data type/format first (e.g., CSV export before PDF + Excel).
5. **R — Rules:** Ship core business invariant first, then layer optional validation/rate-limit/notification rules.

## 3. Dependency & Parallelism Graph

Explicitly tag every task with `Depends on:`:
- **Critical Path:** Schema/contract → Domain logic → Integration wiring → UI/CLI.
- **Parallel Tracks (`Depends on: None` or shared contract):** Once an interface/schema is frozen, backend handler, frontend mock-wired component, and documentation can run independently.

## 4. Cone of Uncertainty & Pre-Mortem Risks (Steve McConnell)

For high-risk tasks (live DB migrations, auth refactors, external billing webhooks), attach:
- **Failure Mode:** What breaks if this step fails mid-way?
- **Detection Signal:** Exact test, log, or metric proving failure immediately.
- **Rollback Plan:** Exact reversible step (migration `down`, feature flag off, revert commit).
