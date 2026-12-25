# DevKit OpenCode (`devkit-opencode`) v2.1

[![Validate DevKit OpenCode](https://github.com/vuloc080611/DevKit-OpenCode/actions/workflows/validate.yml/badge.svg)](https://github.com/vuloc080611/DevKit-OpenCode/actions/workflows/validate.yml)
[![PyPI](https://img.shields.io/pypi/v/devkit-opencode.svg)](https://pypi.org/project/devkit-opencode/)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Skills: 28](https://img.shields.io/badge/Skills-28%20(with%20References)-brightgreen.svg)](docs/SOURCES.md)
[![Agents: 6](https://img.shields.io/badge/Agents-OpenCode%20%7C%20Claude%20%7C%20Cursor%20%7C%20Antigravity%20%7C%20Windsurf%20%7C%20Codex-purple.svg)](INSTALL.md)

**Tiếng Việt** | [English](README.en.md)

Bộ **28 Agent Skills** (kèm 28 bộ tài liệu tham chiếu chuyên sâu) và **10 Custom Slash Commands** theo chuẩn mở [Agent Skills (`agentskills.io`)](https://agentskills.io), hỗ trợ **6 nền tảng AI Coding Agent** (**OpenCode, Claude Code, Cursor, Antigravity, Windsurf, Codex CLI**).

Điểm khác biệt cốt lõi từ **v2.0 → v2.1**: toàn bộ kỹ năng không viết theo cảm tính mà được **chuẩn hóa trực tiếp từ giáo trình Kỹ thuật Phần mềm kinh điển, tiêu chuẩn quốc tế 2025–2026 và báo cáo thực nghiệm ngành** — xem đầy đủ thư mục trích dẫn tại [docs/SOURCES.md](docs/SOURCES.md).

---

## Điểm Nổi Bật Của v2.1

1. **Chuẩn Giáo Trình & Tiêu Chuẩn Quốc Tế (Evidence-Based Skills):**
   - **Bảo mật & Supply Chain:** Cập nhật trọn bộ **OWASP Top 10:2025** (A01+SSRF, A02 Misconfiguration, **A03 Supply Chain**, **A10 Fail-Closed Exceptions**), **OWASP ASVS 5.0**, **OWASP LLM/Agentic 2025**, **NIST SP 800-218 SSDF**, **CIS Docker Benchmark**, **SLSA**.
   - **Chống điểm yếu thực nghiệm của AI Coding:** Tích hợp kết quả **DORA State of DevOps (2025–2026)** (*Small Batches*, *Verification Gate*) và **GitClear "Maintainability Gap" (2025–2026)** (*Search-Before-Write* & *AI-Diff Audit* chống tình trạng clone block tăng 81% và refactoring giảm 70%).
   - **Chuẩn Web, API, DB & Học Thuật:** **RFC 9110 / RFC 9457**, **OpenAPI 3.1**, **W3C WCAG 2.2**, **Core Web Vitals INP ≤ 200ms**, **ISO/IEC/IEEE 29148 & ISO 25010:2023**, **OpenTelemetry**, **Diátaxis**, **C4 Model**, **CLRS (4th ed.)**, **DDIA**, **Google SWE & SRE Books**.
2. **Đa Nền Tảng (Single Source of Truth → 6 AI Agents):**
   - Cài từ cùng 1 nguồn `skills/` sang **OpenCode**, **Claude Code**, **Cursor** (tự sinh `.cursor/rules/devkit.mdc`), **Antigravity**, **Windsurf**, và **Codex CLI**.
3. **Bộ Cài Đặt & CLI Thế Hệ Mới (`devkit` / `install.sh` / `install.ps1`):**
   - Hỗ trợ `--agent`, `--profile` (`core` / `web` / `backend` / `devops` / `student` / `all`), `--symlink` (cập nhật tức thì bằng `git pull`), `--dry-run`, `--uninstall` (gỡ sạch theo `.devkit-manifest.json`, **không xóa nhầm skill cá nhân**), `devkit search` / `devkit show` / `devkit profiles` / `devkit doctor --json`, và **gộp config không phá hủy** (`<!-- DEVKIT:START -->` + JSONC merge + auto-backup).

---

## Nền Tảng AI Coding Agent Được Hỗ Trợ

| `--agent` | Skills (Project) | Skills (Global) | Rules / Config Adapter | Slash Commands |
|---|---|---|---|---|
| `opencode` *(mặc định)* | `.opencode/skills/` | `~/.config/opencode/skills/` | `AGENTS.md` + `opencode.jsonc` (smart merge) | `.opencode/commands/` |
| `claude` | `.claude/skills/` | `~/.claude/skills/` | `CLAUDE.md` (non-destructive marker block) | `.claude/commands/` |
| `cursor` | `.cursor/skills/` | `~/.cursor/skills/` | `.cursor/rules/devkit.mdc` (`alwaysApply: true`) | — |
| `antigravity` | `.agents/skills/` | `~/.gemini/config/skills/` | `AGENTS.md` (non-destructive marker block) | — |
| `windsurf` | `.windsurf/skills/` | `~/.codeium/windsurf/skills/` | `.windsurfrules` / `global_rules.md` | — |
| `codex` | `.agents/skills/` | `~/.agents/skills/` | `AGENTS.md` (non-destructive marker block) | — |

---

## Cài Đặt Nhanh

Xem hướng dẫn đầy đủ (bao gồm chọn profile, symlink, dry-run, doctor và gỡ cài đặt an toàn) tại [INSTALL.md](INSTALL.md) ([English](INSTALL.en.md)).

### Cách 1: Cài 1 Lệnh Bằng Python CLI (`pipx` / `uvx` — Khuyên Dùng)

```bash
# Cài trực tiếp từ GitHub (không cần clone thủ công)
pipx install git+https://github.com/vuloc080611/DevKit-OpenCode.git

# Cài cho OpenCode (mặc định, toàn bộ 28 skills + 10 commands)
devkit install --agent opencode

# Hoặc cài cho Claude Code / Cursor / Antigravity / tất cả 6 agent cùng lúc
devkit install --agent claude --profile web
devkit install --agent antigravity --profile backend
devkit install --agent all --scope project

# Tra cứu nhanh danh sách profile, tìm skill theo từ khóa hoặc xem chi tiết skill
devkit profiles
devkit search owasp
devkit show tdd-workflow

# Kiểm tra sức khỏe cài đặt hoặc gỡ sạch không ảnh hưởng skill cá nhân
devkit doctor --agent all
devkit uninstall --agent opencode
```

### Cách 2: Cài Từ Repo Bằng Script Cross-OS

- **Windows (PowerShell):**

```powershell
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
Set-Location DevKit-OpenCode
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -SkillProfile all
```

- **Linux / macOS:**

```bash
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
cd DevKit-OpenCode
./scripts/install.sh --agent opencode --profile all --symlink
```

---

## Danh Sách 28 Skills Đầy Đủ (100% Có `references/` Chuẩn Ngành)

### A. Planning & Requirements (4 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 1 | [grill-me](skills/grill-me/SKILL.md) | Hỏi làm rõ yêu cầu, edge case, ràng buộc & Non-Goals trước khi code | ISO/IEC/IEEE 29148, Wiegers, Cagan Four Risks |
| 2 | [spec-writer](skills/spec-writer/SKILL.md) | Viết PRD / Feature Spec kèm NFR & Acceptance Criteria Given/When/Then | ISO/IEC/IEEE 29148, ISO/IEC 25010:2023, SBE |
| 3 | [project-planner](skills/project-planner/SKILL.md) | Chia Small Batches theo SPIDR kèm phụ thuộc & bước `Verify` từng task | DORA 2024–2026, Mike Cohn SPIDR, McConnell |
| 4 | [architecture-decision](skills/architecture-decision/SKILL.md) | Viết ADR so sánh phương án (gồm Status Quo), Fitness Functions & chi phí | MADR 4.0, Richards & Ford, Kleppmann DDIA |

### B. Implementation Discipline (4 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 5 | [tdd-workflow](skills/tdd-workflow/SKILL.md) | Kỷ luật Red-Green-Refactor bắt buộc + chọn Test Double đúng cách | Kent Beck TDD, Meszaros xUnit, Khorikov |
| 6 | [incremental-implementation](skills/incremental-implementation/SKILL.md) | Thực thi vertical slice nhỏ + Search-Before-Write chống trùng lặp code | DORA 2025–2026, GitClear 2026, Fowler Seams |
| 7 | [systematic-debugging](skills/systematic-debugging/SKILL.md) | Debug khoa học 6 bước, Infection Chain & Delta Debugging / `git bisect` | Andreas Zeller (*Why Programs Fail*), Agans |
| 8 | [verification-before-done](skills/verification-before-done/SKILL.md) | Cổng bằng chứng bắt buộc sau lần sửa cuối (không đoán, không bỏ sót) | Google SWE Book, NIST SSDF PW.8, DORA |

### C. Code Quality, Security & Operations (7 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 9 | [code-review](skills/code-review/SKILL.md) | Review đa chiều `[Blocker]` → `[Nit]` kèm AI-Diff Audit chống clone/churn | Google/Microsoft ICSE Studies, GitClear 2026 |
| 10 | [security-review](skills/security-review/SKILL.md) | Audit AuthN/AuthZ (IDOR/SSRF), Injection, Supply Chain, Fail-Closed & LLM | OWASP Top 10:2025, ASVS 5.0, LLM 2025, NIST SSDF |
| 11 | [performance-review](skills/performance-review/SKILL.md) | Đo trước tối ưu sau: USE Method, SQL `EXPLAIN`, N+1, Core Web Vitals | Brendan Gregg, Kleppmann DDIA, Core Web Vitals INP |
| 12 | [refactor-safe](skills/refactor-safe/SKILL.md) | Tái cấu trúc bảo toàn 100% behavior bằng Characterization Tests & Seams | Martin Fowler (2nd ed.), Michael Feathers |
| 13 | [code-simplification](skills/code-simplification/SKILL.md) | Giảm độ phức tạp nhận thức, xóa shallow wrapper & abstraction sai | John Ousterhout, Sandi Metz, Cognitive Complexity |
| 14 | [testing-strategy](skills/testing-strategy/SKILL.md) | Thiết kế chiến lược test toàn repo (Unit/Integration/Property/E2E) & diệt flake | Testing Trophy, Test Pyramid, Google SWE Book |
| 15 | [incident-postmortem](skills/incident-postmortem/SKILL.md) | Viết Blameless Postmortem, phân tích Swiss Cheese & Action Items có owner | Google SRE Book Ch.15, Allspaw, Reason |

### D. Daily Dev Tools & Automation (5 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 16 | [git-commit](skills/git-commit/SKILL.md) | Quét secrets, kiểm tra atomicity và viết Conventional Commit từ diff thật | Conventional Commits 1.0, Chris Beams 7 Rules |
| 17 | [changelog-generator](skills/changelog-generator/SKILL.md) | Tổng hợp release notes từ `git log` thật, làm nổi bật Breaking Changes | Keep a Changelog 1.1, SemVer 2.0 |
| 18 | [readme-generator](skills/readme-generator/SKILL.md) | Viết/cập nhật `README.md` đối chiếu 100% với manifest/script/env thật | Standard Readme, GitHub OSS Guides, Diátaxis |
| 19 | [docs-writer](skills/docs-writer/SKILL.md) | Viết docstrings, tài liệu kiến trúc C4 và SRE runbook theo 4 góc Diátaxis | Diátaxis, Google Dev Docs Guide, C4 Model |
| 20 | [ci-cd-pipeline](skills/ci-cd-pipeline/SKILL.md) | Thiết kế GitHub Actions / GitLab CI nhanh, an toàn, pinned SHA & OIDC | NIST SSDF, SLSA, CIS Supply Chain Benchmark |

### E. Web, Backend & Infrastructure (5 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 21 | [api-designer](skills/api-designer/SKILL.md) | Thiết kế REST/GraphQL/Webhook chuẩn idempotency, cursor & error envelope | RFC 9110, RFC 9457, OpenAPI 3.1, Google AIPs, Stripe |
| 22 | [database-schema](skills/database-schema/SKILL.md) | Thiết kế bảng 3NF, index theo query, chống race condition & migration zero-downtime | Kleppmann DDIA, Winand, Sadalage & Fowler |
| 23 | [frontend-component](skills/frontend-component/SKILL.md) | Xây dựng UI component accessible chuẩn AA, mượt INP, không mang "AI slop" | W3C WCAG 2.2 (ISO 40500), WAI-ARIA APG, CWV INP |
| 24 | [docker-setup](skills/docker-setup/SKILL.md) | Viết multi-stage `Dockerfile` chuẩn bảo mật CIS, BuildKit & `compose.yaml` | CIS Docker Benchmark, OCI/BuildKit, SLSA, 12-Factor |
| 25 | [observability-logging](skills/observability-logging/SKILL.md) | Thiết kế wide-event JSON logging, 4 Golden Signals/RED, OTel & health probes | Google SRE Book, Observability Engineering, OTel |

### F. Student & Learning (3 Skills)

| # | Skill | Nhiệm vụ chính | Nguồn chuẩn nền tảng |
|---|---|---|---|
| 26 | [dsa-explainer](skills/dsa-explainer/SKILL.md) | Dạy cấu trúc dữ liệu & thuật toán: trực giác → chạy tay → Loop Invariant → Big-O | CLRS (4th ed.), Skiena, Sedgewick & Wayne |
| 27 | [leetcode-helper](skills/leetcode-helper/SKILL.md) | Gợi ý 4 tầng chống spoil, chẩn đoán `WA`/`TLE`/`MLE` theo ràng buộc $N$ | George Pólya (*How to Solve It*), Vygotsky ZPD |
| 28 | [assignment-helper](skills/assignment-helper/SKILL.md) | Hướng dẫn đồ án/bài tập lớn chuẩn liêm chính học thuật, dàn ý IMRaD & hỏi đáp | ACM/IEEE Ethics, ISO 29148, C4/UML 2.5 |

---

## 10 Custom Slash Commands (`commands/`)

Hoạt động trực tiếp trên **OpenCode** và **Claude Code**:

| Lệnh | Agent | Backing Skill | Mục đích |
|---|---|---|---|
| `/grill <ý tưởng>` | `plan` | [grill-me](skills/grill-me/SKILL.md) | Hỏi rõ yêu cầu, edge case trước khi code (khóa sửa file) |
| `/plan <tính năng>` | `plan` | [project-planner](skills/project-planner/SKILL.md) | Chia Small Batch task có thứ tự + verification step |
| `/tdd <yêu cầu>` | `build` | [tdd-workflow](skills/tdd-workflow/SKILL.md) | Triển khai theo Red-Green-Refactor |
| `/debug <lỗi>` | `build` | [systematic-debugging](skills/systematic-debugging/SKILL.md) | Điều tra nguyên nhân gốc theo 6 bước khoa học |
| `/verify` | `build` | [verification-before-done](skills/verification-before-done/SKILL.md) | Chạy kiểm tra thực tế sau lần sửa cuối |
| `/review <phạm vi>` | `plan` | [code-review](skills/code-review/SKILL.md) | Review code đa chiều + AI-Diff Audit |
| `/security <phạm vi>` | `plan` | [security-review](skills/security-review/SKILL.md) | Audit bảo mật OWASP 2025 / ASVS 5.0 / LLM |
| `/commit` | `build` | [git-commit](skills/git-commit/SKILL.md) | Quét secrets & tạo Conventional Commit chuẩn |
| `/ci <yêu cầu>` | `build` | [ci-cd-pipeline](skills/ci-cd-pipeline/SKILL.md) | Thiết kế hoặc siết bảo mật GitHub Actions / GitLab CI |
| `/postmortem <sự cố>` | `plan` | [incident-postmortem](skills/incident-postmortem/SKILL.md) | Viết báo cáo sự cố Blameless + Swiss Cheese + Action Items |

---

## Kiểm Thử, Đóng Góp & Giấy Phép

```bash
python scripts/validate.py
python -m unittest discover -s tests -v
```

- Danh mục toàn bộ giáo trình, chuẩn quốc tế & báo cáo ngành: [docs/SOURCES.md](docs/SOURCES.md)
- Bộ prompt đánh giá ranh giới trigger: [docs/eval-prompts.md](docs/eval-prompts.md) ([English](docs/eval-prompts.en.md))
- Quy tắc đóng góp & lịch sử phiên bản: [CONTRIBUTING.md](CONTRIBUTING.md) · [CHANGELOG.md](CHANGELOG.md)
- Giấy phép: [MIT License](LICENSE)
