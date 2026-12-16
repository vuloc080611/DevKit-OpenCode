# Safe Incremental Delivery & Anti-Duplication Patterns

Reference playbook for `incremental-implementation`, grounded in **DORA State of DevOps (2025–2026)**, **GitClear "Maintainability Gap" (2025–2026)**, **Martin Fowler (*Branch by Abstraction* & *Feature Toggles*)**, and **Dave Farley (*Modern Software Engineering*)**.

## 1. Countering Empirical AI Failure Modes (DORA & GitClear 2025–2026)

Empirical studies across 600M+ lines of production code highlight two recurring failure modes in AI-assisted implementation:
1. **Duplication Explosion (GitClear 2025–2026):** Cloned code blocks jumped **81%** (up to 8x in heavy AI cohorts) while refactoring moves dropped **70%**, because agents generate new helpers locally instead of checking existing modules.
   - **Mandatory Countermeasure — Search-Before-Write:** Before creating any new utility, validator, formatter, or repository helper, search the repo (`grep`/symbol search) for existing equivalents and reuse or extend them cleanly.
2. **Throughput-vs-Stability Tension (DORA 2025–2026):** Large AI-generated multi-file batches spike *Change Fail Rate* and *Deployment Rework Rate*.
   - **Mandatory Countermeasure — Small Verified Batches:** Keep every slice self-contained (1–4 coupled files, green build + tests before moving to the next slice).

## 2. Three Safe Multi-Slice Seams (Martin Fowler)

Never leave the main branch broken mid-feature. Use one of these three structural seams:

| Pattern | How It Works | Best For |
|---|---|---|
| **Branch by Abstraction** | 1. Introduce an interface around old code. 2. Build new implementation behind the interface in parallel. 3. Flip callers once tests pass. 4. Delete old implementation. | Replacing a storage engine, queue, auth provider, or parser without long-lived merge-hell branches. |
| **Feature Toggle (Flag)** | Gate new behavior behind a runtime/env flag (default `false`), ship dark-launched slices with unit/integration tests, flip on once complete, then remove stale flag. | Multi-PR user-facing features or risky algorithm rollouts. |
| **Expand → Backfill → Contract** | Add new column/field/endpoint alongside old → migrate/dual-write readers → remove deprecated path only after zero callers remain. | Database schemas, public APIs, shared IPC/event contracts. |

## 3. Slice Exit Gate

Before starting Slice `N+1`, verify all four:
- [ ] Searched codebase first (zero accidental copy-paste duplication).
- [ ] All targeted unit/integration tests and typecheck pass *after* the last edit of Slice `N`.
- [ ] No dead stubs, commented-out code, or half-wired exports left behind.
- [ ] Diff stays scoped strictly to Slice `N` (no unrelated formatting churn).
