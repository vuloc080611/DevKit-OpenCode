# Changelog

All notable changes to **DevKit OpenCode (`devkit-opencode`)** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/).

## [2.1.0] - 2026-12-23

### Added
- **Skill Catalog Search & Inspection (`devkit search`, `devkit show`, `devkit list --json`):** Added `devkit_cli/catalog.py` for zero-dependency frontmatter parsing, relevance-ranked keyword search across all 28 skills, section/metadata inspection (`--raw`, `--json`), and JSON output for `devkit list`.
- **New `backend` & `devops` Profiles + `devkit profiles` Command:** Added focused `backend` (18 skills) and `devops` (11 skills) installation profiles alongside `PROFILE_DESCRIPTIONS` and `devkit profiles [--json]`.
- **Structured `--json` Output for `devkit status` & `devkit doctor`:** Added `inspect_status_and_doctor()` for machine-readable agent health diagnostics and deterministic CI exit codes.
- **Catalog, Profile & JSON CLI Test Suite:** Added `tests/test_catalog_and_profiles.py` (pure stdlib `unittest`) verifying frontmatter loading for all 28 canonical skills, profile consistency, relevance ranking, and JSON outputs.

## [2.0.0] - 2026-12-16

### Added
- **Canonical Academic, Standards & Industry Grounding (100% Skill Coverage):**
  - Added [docs/SOURCES.md](docs/SOURCES.md) indexing all canonical software engineering textbooks (DDIA, Google SWE & SRE Books, CLRS 4th ed., Fowler Refactoring 2nd ed., Feathers, Ousterhout, Zeller, Beck, Khorikov, Brendan Gregg, Pólya), international standards (OWASP Top 10:2025, ASVS 5.0, OWASP LLM/Agentic 2025, NIST SP 800-218 SSDF, SLSA, CIS Benchmarks, RFC 9110/9457, OpenAPI 3.1, WCAG 2.2, Core Web Vitals INP, ISO 29148 & ISO 25010:2023, OpenTelemetry, Diátaxis, C4 Model), and 2025–2026 empirical reports (DORA & GitClear).
  - Expanded deep `skills/<name>/references/*.md` coverage from **6/24 → 28/28 skills** (adding 22 new distilled engineering playbooks while keeping every `SKILL.md` lean under 500 lines).
  - Added `## Grounded In (Canonical References)` sections across all 28 skills.
- **4 New High-Impact Skills & 2 New Slash Commands (24 → 28 Skills, 8 → 10 Commands):**
  - `testing-strategy` (Testing Trophy, Test Pyramid, Google Test Sizes, Property-Based Testing, Flaky Test Quarantine).
  - `observability-logging` (Wide-Event JSON logs, Four Golden Signals / RED metrics, OpenTelemetry, Liveness vs Readiness probes, SLO burn rates).
  - `ci-cd-pipeline` + `/ci` command (NIST SSDF, CIS Software Supply Chain Benchmark, SLSA, pinned SHAs, OIDC Trusted Publishing).
  - `incident-postmortem` + `/postmortem` command (Google SRE Book Ch.15, Blameless Postmortems, Swiss Cheese systemic analysis).
- **Multi-Agent Support (`agentskills.io`) Across 6 AI Coding Tools:**
  - Native installation layouts and rule adapters for **OpenCode**, **Claude Code** (`CLAUDE.md` + `.claude/commands/`), **Cursor** (`.cursor/rules/devkit.mdc`), **Antigravity** (`.agents/skills/` & `~/.gemini/config/skills/`), **Windsurf** (`.windsurfrules`), and **Codex CLI**.
- **Zero-Dependency Python CLI (`devkit_cli/` + `pyproject.toml`):**
  - Installable via `pipx install git+https://github.com/vuloc080611/DevKit-OpenCode.git` exposing `devkit` and `devkit-opencode`.
  - Commands: `install`, `uninstall`, `status`, `doctor`, and `list`.
  - Features: `--agent` (single, comma-list, or `all`), `--profile` (`all`, `core`, `web`, `student`), `--symlink` (with Windows NTFS junction/copy fallback), `--dry-run`, manifest-tracked surgical `--uninstall` (`.devkit-manifest.json`), and non-destructive Markdown marker + JSONC deep config merging.
- **Full Bilingual Documentation & Hardened Validation/CI:**
  - Added [INSTALL.en.md](INSTALL.en.md) and [docs/eval-prompts.en.md](docs/eval-prompts.en.md).
  - Added `tests/test_installer.py` covering multi-agent installs, non-destructive merge, dry-run, symlinks, doctor, and surgical uninstall.
  - Upgraded `.github/workflows/validate.yml` to run across **Ubuntu, macOS, and Windows** (Python 3.11 & 3.12) with `shellcheck`, least-privilege `permissions: read`, concurrency cancellation, and full install/doctor/uninstall assertions.

### Changed
- **Upgraded All 24 Existing Skills to v2.0.0:** Updated `security-review` to OWASP Top 10:2025 + ASVS 5.0 + LLM 2025 (including A03 Supply Chain and A10 Fail-Closed Exceptions), `frontend-component` to W3C WCAG 2.2 AA & Core Web Vitals INP ≤ 200ms, `performance-review` to Brendan Gregg's USE Method & INP, `incremental-implementation` & `code-review` with GitClear 2026 Search-Before-Write & AI-Diff Audit checks, and `docker-setup` with CIS Docker Benchmark hardening.
- **Upgraded `scripts/install.sh` & `scripts/install.ps1`:** Added `--agent`, `--profile`/`-SkillProfile`, `--symlink`/`-Symlink`, `--dry-run`/`-DryRun`, and `--uninstall`/`-Uninstall` while remaining 100% backward-compatible with v1.0 flags.
- **Hardened `scripts/validate.py`:** Replaced single-line regex frontmatter parsing with a multi-line YAML frontmatter parser (supporting `>`, `>-`, `|`, `|-`, and nested mappings) and enforced `Grounded In`, `references/*.md` link checks, profile consistency, and `docs/SOURCES.md` sync.

## [1.0.0] - 2026-11-25

### Added
- **24 OpenCode Skills** across 6 lifecycle categories (`skills/<name>/SKILL.md`), **8 Custom Slash Commands** (`commands/*.md`), cross-platform Bash/PowerShell installers with automatic config backups, `scripts/validate.py`, `tests/test_validate.py`, and cross-OS GitHub Actions CI.
- Hardened `Red Flags & Rationalizations to Reject` gates, 6 initial `references/` files, bilingual README (`README.md` / `README.en.md`), `INSTALL.md`, `CONTRIBUTING.md`, and `docs/eval-prompts.md`.

[2.0.0]: https://github.com/vuloc080611/DevKit-OpenCode/compare/v1.0.0...v2.0.0
[1.0.0]: https://github.com/vuloc080611/DevKit-OpenCode/releases/tag/v1.0.0
