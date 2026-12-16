---
name: security-review
description: Audit code, APIs, configs, and dependencies for security vulnerabilities covering OWASP Top 10:2025, ASVS 5.0, OWASP LLM/Agentic 2025, authentication, authorization/IDOR/SSRF, supply-chain risks, mishandling of exceptional conditions, injection, and secrets handling. Use when reviewing auth, payments, file uploads, configs, or running a security audit ("bảo mật", "security audit", "OWASP check"). For general PR quality review, use code-review.
license: MIT
compatibility: opencode, claude-code, cursor, antigravity, windsurf, codex
metadata:
  category: quality
  audience: developers
  version: "2.0.0"
  standards: "OWASP Top 10:2025, OWASP ASVS 5.0, OWASP API Top 10:2023, OWASP LLM Top 10:2025, NIST SSDF SP 800-218"
---

# Security Review — Focused Application Security Audit

Identify exploitable security flaws across trust boundaries, data flows, configurations, and dependencies with concrete remediation steps.

## When to Use

- Auditing authentication, authorization, session/JWT handling, file uploads, webhooks, payment flows, or admin endpoints.
- Before shipping sensitive changes or when user asks for an OWASP / security review.
- **Do NOT use** for general code style feedback (use `code-review`).

## Step-by-Step Security Audit

1. **Map Entry Points, Trust Boundaries & Data-Flow Taint**:
   - Trace untrusted sources (HTTP params, headers, cookies, uploaded files, webhooks, URL params, LLM/tool outputs) through validators/sanitizers to sensitive sinks (DB queries, shell commands, filesystem paths, HTML templates, outbound HTTP requests).
   - If the codebase calls AI/LLM APIs, verify secrets stay server-side and untrusted model/user text never passes unsanitized into SQL, shell, or dangerous tool execution.
2. **Audit Authentication & Session Management**:
   - Password hashing (`bcrypt`/`argon2`, never MD5/SHA-256), constant-time comparisons for tokens/signatures, short-lived access tokens + revocable refresh tokens, secure cookie flags (`HttpOnly`, `Secure`, `SameSite`), brute-force rate limiting.
3. **Audit Authorization (Access Control)**:
   - Verify **every** endpoint/resolver checks both authentication AND object-level ownership/tenant isolation (prevent IDOR/BOLA). Check default-deny policy and admin privilege escalation paths.
4. **Check Injection & Input/Output Sinks**:
   - **SQLi / NoSQLi:** Parameterized queries / ORM bindings only; never string-concatenated queries or raw `$where`/unsanitized query objects.
   - **XSS:** Context-aware escaping; block `dangerouslySetInnerHTML`, `v-html`, raw HTML interpolation without strict sanitization (DOMPurify).
   - **Command Injection:** Never pass user input into shell strings (`exec`, `shell=True`); use argument arrays (`execFile`, `subprocess.run([...], shell=False)`).
   - **Path Traversal:** Canonicalize paths and verify `resolved.startsWith(allowedRoot + path.sep)` for uploads/downloads.
   - **SSRF:** Validate outbound URLs against allowlists and block private/loopback/metadata IP ranges (`169.254.169.254`, `127.0.0.0/8`, `10.0.0.0/8`, `::1`).
5. **Inspect Secrets, Cryptography & Data Exposure**:
   - Search for hardcoded API keys, fallback JWT secrets (`process.env.JWT_SECRET || "dev-secret"`), sensitive fields leaked in API responses/logs (passwords, tokens, PII), and missing CORS/CSRF protections.
6. **Check Supply Chain, Config & Exceptional Conditions (OWASP Top 10:2025 A02, A03, A10)**:
   - **A02 Security Misconfiguration:** Permissive CORS (`origin: "*"` with `credentials: true`), debug stack traces enabled in prod, insecure default headers/cookies.
   - **A03 Software Supply Chain Failures:** Unpinned dependencies/GitHub Actions, lockfile drift, missing `npm audit`/`pip-audit` checks, untrusted build scripts.
   - **A10 Mishandling of Exceptional Conditions:** Verify auth/payment/validation code **fails closed** on timeout, parse error, or exception (never `catch {}` that bypasses an auth check or leaves partial state committed).
7. **Apply Confidence Gate & Report Exploit + Minimal Fix**:
   - Filter out low-confidence theoretical noise: confirm an actual reachable trust-boundary flaw or missing control before flagging `Critical`/`High` (place optional defense-in-depth hardening under `Low`).
   - Rank by Risk (`Critical`, `High`, `Medium`, `Low`) with concrete attack vector and exact remediation code.

## Anti-Patterns (Do Not)

- **DO NOT** assume framework defaults make code safe without verifying route middleware and query filters.
- **DO NOT** rely on client-side validation or hidden UI fields as security controls.
- **DO NOT** report hypothetical issues in dead/unreached code without checking actual data flow first.
- **DO NOT** print or echo real secret values found in `.env` or logs into outputs — redact them.

## Security Checklist

- [ ] AuthN: strong hashing, signed/verified tokens, brute-force protection
- [ ] AuthZ: object/tenant ownership enforced on every mutating & private read route
- [ ] Injection: SQLi, XSS, Command Injection, Path Traversal, SSRF checked
- [ ] Secrets: no hardcoded keys or insecure default fallbacks; no PII/tokens in logs
- [ ] Transport & Browser: CORS, CSRF, Helmet/CSP headers, secure cookies verified
- [ ] Files & Webhooks: MIME/magic-bytes + size limits + signature verification (`crypto.timingSafeEqual`)
- [ ] Supply Chain & Fail-Closed Exceptions (OWASP A03 & A10:2025): pinned deps/actions, fail-closed error handlers, alerting logs

## Grounded In (Canonical References)

- **OWASP Top 10:2025** — including A01 (Broken Access Control + SSRF), A02 (Security Misconfiguration), **A03 (Software Supply Chain Failures)**, and **A10 (Mishandling of Exceptional Conditions)**.
- **OWASP ASVS 5.0 (2025)** — 17-chapter outcome-based verification standard (Web Frontend, Self-Contained Tokens/JWT, OAuth/OIDC).
- **OWASP API Security Top 10 (2023)** & **OWASP Top 10 for LLM & Agentic Applications (2025)** — BOLA, Indirect Prompt Injection, unauthorized tool invocation.
- **NIST SP 800-218 (SSDF v1.1 / Draft 1.2)** — secure software verification and supply-chain governance.

## Reference Files

- For detailed stack-specific checks aligned with OWASP Top 10:2025, ASVS 5.0, and LLM/Agentic security, see [owasp-stack-checklists.md](references/owasp-stack-checklists.md).

## Examples

### Example: Auditing a File Export & Webhook Handler
**Input:**
> "Kiểm tra bảo mật cho route download invoice và webhook callback thanh toán này."

**Output:**
> ### Security Audit Findings
>
> 1. **[Critical] Path Traversal in `GET /invoices/download` (`src/routes/invoices.ts:19`)**
>    - **Issue:** `path.join(UPLOAD_DIR, req.query.file)` lets an attacker pass `../../.env` to read arbitrary server files.
>    - **Fix:** Allowlist filename pattern or resolve `const target = path.resolve(UPLOAD_DIR, path.basename(file))` and assert `target.startsWith(path.resolve(UPLOAD_DIR) + path.sep)` PLUS verify invoice ownership (`invoice.userId === req.user.id`).
> 2. **[High] Non-constant-time / unverified webhook signature (`src/routes/webhook.ts:11`)**
>    - **Issue:** Signature uses `req.headers["x-sig"] === expectedSig` and parses JSON before verifying raw body HMAC.
>    - **Fix:** Compute HMAC-SHA256 over the raw request buffer and compare with `crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))`.
> 3. **[Medium] Secret fallback in JWT config (`src/config/auth.ts:4`)**
>    - **Issue:** `JWT_SECRET = process.env.JWT_SECRET ?? "secret123"` allows forged tokens if env var is missing in prod.
>    - **Fix:** Fail fast on startup when `JWT_SECRET` is unset or `< 32` chars.
