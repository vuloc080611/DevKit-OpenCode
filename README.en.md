# DevKit OpenCode (`devkit-opencode`) v2.1

[![Validate DevKit OpenCode](https://github.com/vuloc080611/DevKit-OpenCode/actions/workflows/validate.yml/badge.svg)](https://github.com/vuloc080611/DevKit-OpenCode/actions/workflows/validate.yml)
[![PyPI](https://img.shields.io/pypi/v/devkit-opencode.svg)](https://pypi.org/project/devkit-opencode/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills: 28](https://img.shields.io/badge/Skills-28%20(with%20References)-brightgreen.svg)](docs/SOURCES.md)
[![Agents: 6](https://img.shields.io/badge/Agents-OpenCode%20%7C%20Claude%20%7C%20Cursor%20%7C%20Antigravity%20%7C%20Windsurf%20%7C%20Codex-purple.svg)](INSTALL.en.md)

[Tiếng Việt](README.md) | **English**

An evidence-based suite of **28 Agent Skills** (100% paired with deep `references/` playbooks) and **10 Custom Slash Commands** built on the open [Agent Skills specification (`agentskills.io`)](https://agentskills.io), supporting **6 AI coding agents**: **OpenCode, Claude Code, Cursor, Antigravity, Windsurf, and Codex CLI**.

Every skill in **v2.1** is grounded in canonical software engineering textbooks, 2025–2026 international standards, and empirical engineering reports — see the full bibliography in [docs/SOURCES.md](docs/SOURCES.md).

---

## What Makes v2.1 Different

1. **Grounded in Canonical Textbooks, Standards & Empirical Studies:**
   - **Security & Supply Chain:** Updated for **OWASP Top 10:2025** (A01+SSRF, A02 Misconfiguration, **A03 Supply Chain Failures**, **A10 Fail-Closed Exceptional Conditions**), **OWASP ASVS 5.0**, **OWASP LLM/Agentic Top 10:2025**, **NIST SP 800-218 SSDF**, **CIS Benchmarks**, and **SLSA**.
   - **Empirical Countermeasures for AI Coding Failure Modes:** Incorporates **DORA (2025–2026)** (*Small Batches*, post-edit *Verification Gate*) and **GitClear "Maintainability Gap" (2025–2026)** (*Search-Before-Write* and *AI-Diff Audit* countering +81% cloned blocks and -70% refactoring).
   - **Core Engineering & CS Foundations:** **RFC 9110 / RFC 9457**, **OpenAPI 3.1**, **W3C WCAG 2.2**, **Core Web Vitals (INP ≤ 200ms)**, **ISO/IEC/IEEE 29148 & ISO 25010:2023**, **OpenTelemetry**, **Diátaxis**, **C4 Model**, **CLRS (4th ed.)**, **DDIA**, and **Google SWE & SRE Books**.
2. **One Source of Truth → 6 AI Coding Agents:**
   - Install natively to **OpenCode**, **Claude Code**, **Cursor** (auto-generates `.cursor/rules/devkit.mdc`), **Antigravity**, **Windsurf**, and **Codex CLI**.
3. **Zero-Dependency CLI & Safe Cross-OS Installers:**
   - `devkit` CLI (`pipx` / `uvx`) plus upgraded `scripts/install.sh` & `scripts/install.ps1` with `--agent`, `--profile` (`core`, `web`, `backend`, `devops`, `student`, `all`), `--symlink`, `--dry-run`, `--uninstall` (manifest-tracked surgical removal), `devkit search` / `devkit show` / `devkit profiles` / `devkit doctor --json`, and **non-destructive config merging**.

---

## Supported AI Coding Agents

| `--agent` | Project Skills | Global Skills | Rules / Config Adapter | Slash Commands |
|---|---|---|---|---|
| `opencode` *(default)* | `.opencode/skills/` | `~/.config/opencode/skills/` | `AGENTS.md` + `opencode.jsonc` (smart merge) | `.opencode/commands/` |
| `claude` | `.claude/skills/` | `~/.claude/skills/` | `CLAUDE.md` (marker-bounded merge) | `.claude/commands/` |
| `cursor` | `.cursor/skills/` | `~/.cursor/skills/` | `.cursor/rules/devkit.mdc` (`alwaysApply: true`) | — |
| `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` | `AGENTS.md` (marker-bounded merge) | — |
| `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` | `.windsurfrules` / `global_rules.md` | — |
| `codex` | `.agents/skills/` | `~/.agents/skills/` | `AGENTS.md` (marker-bounded merge) | — |

---

## Quick Installation

See [INSTALL.en.md](INSTALL.en.md) ([Tiếng Việt](INSTALL.md)) for full instructions, profiles, symlinks, and troubleshooting.

### Option 1: 1-Command Python CLI (`pipx` — Recommended)

```bash
pipx install git+https://github.com/vuloc080611/DevKit-OpenCode.git

# Install all 28 skills + 10 commands for OpenCode (default)
devkit install --agent opencode

# Or install for Claude Code, Cursor, Antigravity, or all 6 agents
devkit install --agent claude --profile web
devkit install --agent antigravity --profile backend
devkit install --agent all --scope project

# Explore profiles, search skills by keyword, or inspect any SKILL.md
devkit profiles
devkit search owasp
devkit show tdd-workflow

# Verify installation health or uninstall cleanly without touching personal skills
devkit doctor --agent all
devkit uninstall --agent opencode
```

### Option 2: Cross-OS Scripts (from Git Clone)

```bash
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
cd DevKit-OpenCode

# Linux / macOS
./scripts/install.sh --agent opencode --profile all --symlink

# Windows (PowerShell)
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -SkillProfile all
```

---

## Complete Skill Catalog (28 Skills — 100% with Deep `references/`)

### A. Planning & Requirements (4 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 1 | [grill-me](skills/grill-me/SKILL.md) | Relentlessly clarify requirements, edge cases, and non-goals before coding | ISO/IEC/IEEE 29148, Wiegers, Cagan Four Risks |
| 2 | [spec-writer](skills/spec-writer/SKILL.md) | Write crisp PRDs with NFRs and Given/When/Then acceptance criteria | ISO/IEC/IEEE 29148, ISO/IEC 25010:2023, SBE |
| 3 | [project-planner](skills/project-planner/SKILL.md) | Break specs into Small-Batch SPIDR tasks with per-task verification | DORA 2024–2026, Mike Cohn SPIDR, McConnell |
| 4 | [architecture-decision](skills/architecture-decision/SKILL.md) | Author objective ADRs comparing options, ops cost, and Fitness Functions | MADR 4.0, Richards & Ford, Kleppmann DDIA |

### B. Implementation Discipline (4 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 5 | [tdd-workflow](skills/tdd-workflow/SKILL.md) | Strict Red-Green-Refactor with disciplined Test Double selection | Kent Beck TDD, Meszaros xUnit, Khorikov |
| 6 | [incremental-implementation](skills/incremental-implementation/SKILL.md) | Small green vertical slices with Search-Before-Write anti-duplication | DORA 2025–2026, GitClear 2026, Fowler Seams |
| 7 | [systematic-debugging](skills/systematic-debugging/SKILL.md) | 6-step scientific debugging, Infection Chains, Delta Debugging & `git bisect` | Andreas Zeller (*Why Programs Fail*), Agans |
| 8 | [verification-before-done](skills/verification-before-done/SKILL.md) | Mandatory fresh post-edit execution evidence gate before claiming done | Google SWE Book, NIST SSDF PW.8, DORA |

### C. Code Quality, Security & Operations (7 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 9 | [code-review](skills/code-review/SKILL.md) | Severity-ranked multi-dimensional review with AI-Diff Audit | Google/Microsoft ICSE Studies, GitClear 2026 |
| 10 | [security-review](skills/security-review/SKILL.md) | Audit AuthN/AuthZ/IDOR/SSRF, Injection, Supply Chain, Fail-Closed & LLM | OWASP Top 10:2025, ASVS 5.0, LLM 2025, NIST SSDF |
| 11 | [performance-review](skills/performance-review/SKILL.md) | Measure-first optimization via USE Method, SQL plans & Core Web Vitals | Brendan Gregg, Kleppmann DDIA, Core Web Vitals INP |
| 12 | [refactor-safe](skills/refactor-safe/SKILL.md) | Behavior-preserving restructuring via Characterization Tests & Seams | Martin Fowler (2nd ed.), Michael Feathers |
| 13 | [code-simplification](skills/code-simplification/SKILL.md) | Remove shallow wrappers, deep nesting, and cognitive complexity | John Ousterhout, Sandi Metz, Cognitive Complexity |
| 14 | [testing-strategy](skills/testing-strategy/SKILL.md) | Design repo-wide test architecture (Unit/Integration/Property/E2E) & flake control | Testing Trophy, Test Pyramid, Google SWE Book |
| 15 | [incident-postmortem](skills/incident-postmortem/SKILL.md) | Author blameless postmortems with Swiss Cheese analysis & owned actions | Google SRE Book Ch.15, Allspaw, Reason |

### D. Daily Dev Tools & Automation (5 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 16 | [git-commit](skills/git-commit/SKILL.md) | Scan secrets, enforce atomicity, and craft Conventional Commits from real diffs | Conventional Commits 1.0, Chris Beams 7 Rules |
| 17 | [changelog-generator](skills/changelog-generator/SKILL.md) | Build Keep-a-Changelog release notes from real `git log` / tags | Keep a Changelog 1.1, SemVer 2.0 |
| 18 | [readme-generator](skills/readme-generator/SKILL.md) | Generate/update `README.md` verified against real scripts & env files | Standard Readme, GitHub OSS Guides, Diátaxis |
| 19 | [docs-writer](skills/docs-writer/SKILL.md) | Author Diátaxis-classified docs, docstrings, C4 diagrams & SRE runbooks | Diátaxis, Google Dev Docs Guide, C4 Model |
| 20 | [ci-cd-pipeline](skills/ci-cd-pipeline/SKILL.md) | Build fast, supply-chain-hardened GitHub Actions / GitLab CI with OIDC | NIST SSDF, SLSA, CIS Supply Chain Benchmark |

### E. Web, Backend & Infrastructure (5 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 21 | [api-designer](skills/api-designer/SKILL.md) | Design REST/GraphQL/webhook contracts with idempotency & RFC 9457 errors | RFC 9110, RFC 9457, OpenAPI 3.1, Google AIPs, Stripe |
| 22 | [database-schema](skills/database-schema/SKILL.md) | Model 3NF schemas, query-driven indexes, concurrency defenses & safe migrations | Kleppmann DDIA, Winand, Sadalage & Fowler |
| 23 | [frontend-component](skills/frontend-component/SKILL.md) | Build WCAG 2.2 AA accessible, INP-responsive UI components without AI slop | W3C WCAG 2.2 (ISO 40500), WAI-ARIA APG, CWV INP |
| 24 | [docker-setup](skills/docker-setup/SKILL.md) | Write CIS-hardened multi-stage Dockerfiles, BuildKit & healthchecked Compose | CIS Docker Benchmark, OCI/BuildKit, SLSA, 12-Factor |
| 25 | [observability-logging](skills/observability-logging/SKILL.md) | Instrument wide-event JSON logs, 4 Golden Signals/RED, OTel & health probes | Google SRE Book, Observability Engineering, OTel |

### F. Student & Learning (3 Skills)
| # | Skill | Purpose | Canonical Foundations |
|---|---|---|---|
| 26 | [dsa-explainer](skills/dsa-explainer/SKILL.md) | Teach DSA with intuition, dry-run traces, Loop Invariants & Big-O proofs | CLRS (4th ed.), Skiena, Sedgewick & Wayne |
| 27 | [leetcode-helper](skills/leetcode-helper/SKILL.md) | 4-tier anti-spoiler coding coaching & constraint-driven `WA`/`TLE` debugging | George Pólya (*How to Solve It*), Vygotsky ZPD |
| 28 | [assignment-helper](skills/assignment-helper/SKILL.md) | Ethical coursework & capstone mentoring (IMRaD reports, C4/UML, viva prep) | ACM/IEEE Ethics, ISO 29148, C4/UML 2.5 |

---

## 10 Custom Slash Commands (`commands/`)

Supported natively in **OpenCode** and **Claude Code**:

| Command | Agent | Backing Skill | Purpose |
|---|---|---|---|
| `/grill <idea>` | `plan` | [grill-me](skills/grill-me/SKILL.md) | Clarify scope & edge cases before coding (read-only) |
| `/plan <feature>` | `plan` | [project-planner](skills/project-planner/SKILL.md) | Break feature into verified Small-Batch tasks |
| `/tdd <task>` | `build` | [tdd-workflow](skills/tdd-workflow/SKILL.md) | Implement strictly via Red-Green-Refactor |
| `/debug <issue>` | `build` | [systematic-debugging](skills/systematic-debugging/SKILL.md) | Run 6-step scientific root-cause debugging |
| `/verify` | `build` | [verification-before-done](skills/verification-before-done/SKILL.md) | Run fresh post-edit verification checks |
| `/review <scope>` | `plan` | [code-review](skills/code-review/SKILL.md) | Perform severity-ranked code review + AI-Diff Audit |
| `/security <scope>` | `plan` | [security-review](skills/security-review/SKILL.md) | Audit OWASP 2025, ASVS 5.0, IDOR, injection & secrets |
| `/commit` | `build` | [git-commit](skills/git-commit/SKILL.md) | Scan secrets & craft accurate Conventional Commits |
| `/ci <scope>` | `build` | [ci-cd-pipeline](skills/ci-cd-pipeline/SKILL.md) | Design or harden CI/CD pipelines (SLSA / OIDC) |
| `/postmortem <incident>` | `plan` | [incident-postmortem](skills/incident-postmortem/SKILL.md) | Write blameless postmortem & systemic action items |

---

## Validation, Evaluation & Contributing

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

- Canonical sources & bibliography: [docs/SOURCES.md](docs/SOURCES.md)
- Trigger boundary evaluation suite: [docs/eval-prompts.en.md](docs/eval-prompts.en.md) ([Tiếng Việt](docs/eval-prompts.md))
- Contributing guide & release history: [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
- License: [MIT License](LICENSE)
