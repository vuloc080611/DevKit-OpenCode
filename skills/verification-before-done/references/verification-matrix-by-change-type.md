# Verification Evidence Matrix by Change Type

Reference guide for `verification-before-done`, grounded in **Google (*Software Engineering at Google*, Ch. 11–14)**, **NIST SP 800-218 SSDF (`PW.8` Test Executable Code)**, and **DORA State of DevOps (2025–2026)**.

## 1. Required Fresh Evidence by Change Type

Run **every applicable check AFTER your very last edit** and quote exact observed counts/exit codes:

| Change Type | Minimum Required Fresh Verification | Common Gaps to Disclose Explicitly |
|---|---|---|
| **Domain / Business Logic** | Unit tests for new & edge paths + full existing test suite + typecheck/lint | Integration with external vendor API if mocked |
| **Bug Fix** | Reproducer test that failed before fix & passes after + broader regression suite | Environment-specific flake (e.g., OS/concurrency) if only run locally |
| **API / Schema Contract** | Integration tests hitting real routes/validators + schema/OpenAPI validation + negative auth/4xx tests | Live production traffic replay |
| **Database Migration** | Clean-DB `migrate up` + rollback/down check (if reversible) + query plan (`EXPLAIN`) for new indexes | Large production-scale table lock behavior |
| **Frontend / UI Component** | Typecheck + build + component/a11y tests + keyboard/responsive verification | Visual cross-browser check (Safari/Firefox) if uninspected |
| **Security / Auth Change** | Positive + negative authorization tests (401/403/IDOR), secret scan, dependency audit (`npm audit`/`pip-audit`) | Dynamic penetration testing |
| **Docker / CI / Infra** | `docker build`, `docker compose config`, workflow linter (`actionlint`/`shellcheck`), dry-run smoke test | Live production cluster deploy |

## 2. Output Integrity Checks (Google SWE Book & NIST SSDF PW.8)

Never trust a green exit code `0` blindly — inspect the output for silent false positives:
- **Zero-test trap:** `0 tests collected` or `0 tests matched filter` often exits `0` or looks clean while proving nothing.
- **Hidden skips:** Check for newly skipped (`SKIP`, `xit`, `@pytest.mark.skip`) or `xfail` tests masking failures.
- **Dirty tree check:** Run `git status` and `git diff --stat` to ensure no temporary debug files, `.env` leaks, or unintended edits remain.
- **Exact scope reporting:** Distinguish clearly between *"targeted test file passed (12/12)"* and *"full suite passed (340/340)"*.
