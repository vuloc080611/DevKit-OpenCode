---
name: ci-cd-pipeline
description: Use whenever creating, hardening, or speeding up GitHub Actions, GitLab CI, or release automation workflows ("viết CI/CD", "GitHub Actions", "pipeline bị chậm", "harden CI", "release workflow"). Enforces least-privilege permissions, pinned action SHAs, dependency caching, matrix checks, and supply-chain provenance (NIST SSDF & SLSA).
license: MIT
compatibility: opencode, claude-code, cursor, antigravity, windsurf, codex
metadata:
  category: devtools
  audience: developers
  version: "2.0.0"
  standards: "NIST SP 800-218 SSDF, SLSA Build Track, CIS Software Supply Chain Benchmark, DORA CI/CD"
---

# CI/CD Pipeline — Fast, Secure & Reproducible Automation

Build CI/CD pipelines that catch defects in minutes, protect secrets against fork/PR injection, and ship reproducible artifacts cleanly.

## When to Use

- Writing or refactoring `.github/workflows/*.yml`, `.gitlab-ci.yml`, or release/publish automation (PyPI, npm, Docker, GitHub Releases).
- Auditing CI workflows for supply-chain risks (`pull_request_target` injection, unpinned actions, excessive `GITHUB_TOKEN` permissions).
- Optimizing slow CI runs using dependency caching, concurrency cancellation, and parallel job splits.
- **Do NOT use** to containerize the application itself (pair with `docker-setup`).

## Step-by-Step Workflow

1. **Inspect Project Tooling & Required Quality Gates**:
   - Read manifest files (`package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`), lockfiles, OS/runtime version matrices, and existing workflows so CI commands match local verification verbatim.
2. **Enforce Supply-Chain & Permission Hardening First (CIS / SLSA / NIST SSDF)**:
   - Declare top-level **minimal `permissions: { contents: read }`** and elevate only on the specific job that needs write access (e.g., `id-token: write` for PyPI/npm OIDC trusted publishing).
   - **Pin third-party GitHub Actions** to full 40-char commit SHAs (with `# v4.x.y` comment for readability) on high-security/production repos, or at minimum verified official major tags when team policy specifies.
   - **Prevent Script Injection:** Never interpolate untrusted `${{ github.event.pull_request.title }}`, branch names, or issue bodies directly inside `run:` shell commands — pass them via `env:` variables.
   - Avoid `pull_request_target` checking out untrusted PR head code.
3. **Design Fast, Deterministic Job Topology**:
   - Add `concurrency: { group: "${{ github.workflow }}-${{ github.ref }}", cancel-in-progress: true }` on PR runs to stop stale runs immediately.
   - Separate fast static checks (`lint`, `typecheck`, `security audit`) from slower matrix jobs (`tests` across OS/runtime versions) so failures surface in < 60s.
   - Enable built-in lockfile caching (`cache: npm` / `pnpm` / `pip` / `uv`) and set explicit `timeout-minutes` on every job so hung runs never burn quota.
4. **Automate Safe Releases & Supply-Chain Artifacts**:
   - Trigger publish jobs strictly on version tags (`v*`) or GitHub Releases, require passing tests first, prefer **OIDC Trusted Publishing** over long-lived static API tokens, and attach build provenance/checksums (SLSA).
5. **Validate Workflow Syntax & Dry-Run Checks**:
   - Verify YAML validity, script commands, and `actionlint` / `shellcheck` if available (`verification-before-done`).

## Anti-Patterns (Do Not)

- **DO NOT** leave default broad `permissions: write-all` on workflows triggered by external pull requests.
- **DO NOT** run `curl ... | bash` without pinned versions/checksums or interpolate `${{ github.event.* }}` directly into inline bash strings.
- **DO NOT** omit `timeout-minutes` (GitHub Actions defaults to 6 hours — one hung test can silently lock runners).
- **DO NOT** hardcode secrets or rely on long-lived static deploy keys when OIDC Trusted Publishing works.

## Grounded In (Canonical References)

- **NIST SP 800-218 (SSDF v1.1 / Draft 1.2)** — protecting build environments (`PS.1`, `PO.3`) and automated pre-release verification (`PW.8`).
- **SLSA (Supply-chain Levels for Software Artifacts)** — isolated ephemeral builds and verifiable artifact provenance.
- **CIS Software Supply Chain Security Benchmark (GitHub / GitLab)** — least-privilege `GITHUB_TOKEN`, pinned action SHAs, and preventing PR script injection.
- **DORA State of DevOps Reports (2024–2026)** — fast automated feedback loops driving low Lead Time and low Change Fail Rate.

## Reference Files

- For secure GitHub Actions templates (CI matrix, OIDC Trusted Publishing, script-injection traps), see [supply-chain-ci-patterns.md](references/supply-chain-ci-patterns.md).

## Examples

### Example: Hardened Python CI + OIDC Release Workflow
**Input:**
> "Viết GitHub Actions CI cho package Python `pyproject.toml` chạy test trên Ubuntu + Windows, có cache, chặn script injection và publish PyPI an toàn bằng OIDC."

**Output Highlights:**
> - **`.github/workflows/ci.yml`:** Top-level `permissions: { contents: read }`, `concurrency` cancel-in-progress on PRs, `timeout-minutes: 15`, parallel `lint` (`ruff` + `mypy --strict`) and `test` matrix (`ubuntu-latest`, `windows-latest` × Python `3.11`, `3.12`) with pip cache.
> - **`.github/workflows/release.yml`:** Triggered on `release: [published]`, runs build + `twine check`, then publishes via `pypa/gh-action-pypi-publish` with `permissions: { id-token: write }` (zero stored `PYPI_API_TOKEN` secret!).
