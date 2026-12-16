---
name: incident-postmortem
description: Use whenever writing a post-incident review, outage retrospective, or root-cause analysis after a production bug, downtime, or data incident ("viết postmortem", "báo cáo sự cố", "incident review", "RCA", "outage retrospective"). Produces a blameless timeline, systemic contributing factors, impact metrics, and owned corrective action items.
license: MIT
compatibility: opencode, claude-code, cursor, antigravity, windsurf, codex
metadata:
  category: quality
  audience: developers
  version: "2.0.0"
  standards: "Google SRE Book Ch.15 (Postmortem Culture), John Allspaw Blameless Postmortems, James Reason Swiss Cheese Model"
---

# Incident Postmortem — Blameless Systemic Learning

Turn production incidents and severe regressions into permanent system hardening — focusing on missing guardrails and process gaps rather than blaming individuals.

## When to Use

- After a production outage, sev-1/sev-2 incident, failed deployment/migration, security exposure, or major customer-facing regression.
- When documenting lessons learned and concrete preventive engineering work from real incident logs/timelines.
- **Do NOT use** while the incident is still actively unmitigated and you need live root-cause debugging (use `systematic-debugging` first, then run `incident-postmortem` after recovery).

## Step-by-Step Workflow

1. **Gather Ground-Truth Evidence (Never Guess Timestamps or Impact)**:
   - Collect actual timestamps (UTC), alerting logs, deployment SHAs, git commits, monitoring graphs, and customer-visible error counts.
   - Mark any unknown duration or metric explicitly as `[TBD — verify from logs]` instead of fabricating numbers.
2. **Quantify Real User & Business Impact**:
   - State exact duration (**TTD** Time to Detect, **TTM** Time to Mitigate, **TTR** Time to Resolve), affected endpoints/users/regions, and whether any data was lost or corrupted.
3. **Construct an Objective, Minute-by-Minute Timeline (UTC)**:
   - Record trigger event → alert fired → triage steps → mitigation applied → full verification of recovery.
4. **Analyze Systemic Contributing Factors (Swiss Cheese Model, Not Single "Human Error")**:
   - Never stop at *"Engineer X ran the wrong command"*. Ask **why the system allowed a single action to cause an outage**: missing staging parity? missing `lock_timeout`? missing CI check? missing alert? slow rollback?
   - Apply structured **5 Whys / Contributing Factors** across Detection, Prevention, and Mitigation layers.
5. **Define Specific, Owned, Prioritized Action Items**:
   - Every action item must specify **Category** (*Prevent*, *Detect*, *Mitigate*), **Concrete Deliverable**, **Priority** (`P0`/`P1`/`P2`), **Owner**, and **Target Date / Ticket**.
   - Highlight **What Went Well** alongside **What Went Wrong** and **Where We Got Lucky**.

## Anti-Patterns (Do Not)

- **DO NOT** name-and-shame individuals or write *"action item: be more careful next time"* ("being more careful" is not an engineering control!).
- **DO NOT** fabricate metrics, timestamps, error rates, or customer counts not backed by real logs.
- **DO NOT** write 20 vague unowned action items that rot in a doc forever — prioritize 3–6 high-leverage systemic fixes.
- **DO NOT** skip *"Where We Got Lucky"* (e.g., *"incident happened at 03:00 UTC low traffic"*) — luck hides future sev-1 risks.

## Postmortem Template

```markdown
# Postmortem: <Short Incident Title>

- **Date:** YYYY-MM-DD | **Severity:** SEV-1 / SEV-2 / SEV-3
- **Duration:** <Total> (TTD: <X>m · TTM: <Y>m · TTR: <Z>m)
- **Summary:** <2-3 sentences: what happened, user impact, how mitigated>

## 1. Impact
- Affected scope, error rate / failed requests, data integrity status.

## 2. Timeline (UTC)
| Time (UTC) | Event |
|---|---|
| HH:MM | ... |

## 3. Root Cause & Contributing Factors (Systemic)
- **Trigger:** ...
- **Why guardrails didn't catch it (Swiss Cheese layers):** ...

## 4. Reflection
- **What went well:** ...
- **What went poorly:** ...
- **Where we got lucky:** ...

## 5. Action Items
| Type | Action | Priority | Owner | Target |
|---|---|---|---|---|
| Prevent / Detect / Mitigate | ... | P0/P1 | @owner | YYYY-MM-DD |
```

## Grounded In (Canonical References)

- **Betsy Beyer et al. (Google)** — *Site Reliability Engineering (SRE Book)*, Ch. 15 (*Postmortem Culture: Learning from Failure*).
- **John Allspaw (Etsy)** — *Blameless Postmortems and a Just Culture* — replacing human-blame narratives with systemic hazard analysis.
- **James Reason** — *Human Error* (*Swiss Cheese Model*) — outages happen when multiple organizational, technical, and monitoring defenses align in failure.

## Reference Files

- For the Swiss Cheese failure layers checklist and strong vs weak Action Item examples, see [blameless-postmortem-guide.md](references/blameless-postmortem-guide.md).

## Examples

### Example: Post-Incident Review for a Migration Table Lock Outage
**Input:**
> "Hôm qua deploy migration `ADD COLUMN ... NOT NULL DEFAULT` trên bảng `orders` 8 triệu dòng làm API checkout timeout 12 phút trước khi rollback. Viết postmortem chuẩn giúp team."

**Output Highlights:**
> - **Blameless Framing:** Focused on missing migration lint/lock guards rather than blaming the author of the migration.
> - **Systemic Contributing Factors:** (1) Migration runner had no `SET lock_timeout = '3s'`, (2) CI lacked a migration safety check (`squawk`/strong-migrations), (3) Readiness probe stalled behind blocked DB pool connections.
> - **Concrete Action Items:** `P0 Prevent` — enforce `lock_timeout = '3s'` globally in migration runner; `P1 Prevent` — add CI check flagging blocking `ALTER TABLE` / non-concurrent `CREATE INDEX`; `P1 Detect` — add Postgres blocked-locks alert (> 10s).
