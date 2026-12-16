# Supply-Chain Secure CI/CD Patterns (NIST SSDF, CIS & SLSA)

Reference guide for `ci-cd-pipeline`, grounded in **CIS Software Supply Chain Benchmark**, **NIST SP 800-218 SSDF**, and **SLSA Build Track**.

## 1. Top 5 GitHub Actions Security Controls

| Control | Vulnerable Pattern | Hardened Pattern |
|---|---|---|
| **Token Permissions** | Omitting `permissions:` (defaults to read/write on older repos) | Set top-level `permissions: { contents: read }`; grant write only on exact job needing it |
| **Action Pinning** | `uses: thirdparty/action@main` (mutable branch!) | `uses: thirdparty/action@<40-char-commit-sha> # v2.1.0` |
| **Script Injection** | `run: echo "${{ github.event.pull_request.title }}"` | Pass via `env: PR_TITLE: ${{ github.event.pull_request.title }}` and quote `"$PR_TITLE"` |
| **Fork PR Safety** | `pull_request_target` + `actions/checkout` of `github.event.pull_request.head.sha` | Use standard `pull_request` (isolated secrets, read-only token) |
| **Publishing Auth** | Static `NPM_TOKEN` / `PYPI_API_TOKEN` repo secret | **OIDC Trusted Publishing** (`permissions: { id-token: write }`) with short-lived tokens |

## 2. Speed & Cost Hygiene Checklist

- **Cancel superseded PR runs:**
  ```yaml
  concurrency:
    group: ${{ github.workflow }}-${{ github.event.pull_request.number || github.ref }}
    cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}
  ```
- **Always set `timeout-minutes`:** `10–20` min for lint/unit jobs, `30` min max for E2E/build jobs.
- **Fail fast on static gates:** Run `lint` + `typecheck` in a tiny parallel job so trivial errors fail in 20 seconds instead of waiting 8 minutes behind a full browser matrix.
- **Dependency audits in CI:** Run `npm audit --audit-level=high` / `pip-audit` on a scheduled cron + dependency-file PRs so new CVEs surface early without blocking unrelated hotfixes unexpectedly.
