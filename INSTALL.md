# Hướng Dẫn Cài Đặt `devkit-opencode` v2.0

**Tiếng Việt** | [English](INSTALL.en.md)

Tài liệu này hướng dẫn cài đặt **28 Agent Skills** (kèm 28 thư mục `references/`), **10 Custom Slash Commands**, và file quy tắc/cấu hình cho **6 AI Coding Agents**: **OpenCode, Claude Code, Cursor, Antigravity, Windsurf, và Codex CLI**.

---

## Yêu Cầu

- Python **3.10+** (cho CLI `devkit` và đầy đủ tính năng đa agent / `--uninstall` / smart config merge).
- Git (nếu cài từ source clone hoặc dùng `--symlink`).

---

## Cách 1: Cài 1 Lệnh Với `pipx` / `uv` (Khuyên Dùng)

```bash
# Cài đặt CLI toàn cục từ GitHub
pipx install git+https://github.com/vuloc080611/DevKit-OpenCode.git

# Xem các skill trong từng profile (all | core | web | student)
devkit list --profile core
devkit list --profile web
devkit list --profile student

# Cài cho OpenCode (global ~/.config/opencode/)
devkit install --agent opencode --profile all

# Cài cho Claude Code, Cursor, Antigravity, Windsurf hoặc Codex
devkit install --agent claude --profile web
devkit install --agent cursor --scope project
devkit install --agent antigravity --profile all
devkit install --agent all --dry-run   # Xem trước mọi thay đổi mà không ghi file
```

### Kiểm tra sức khỏe & gỡ cài đặt an toàn

```bash
devkit status --agent all
devkit doctor --agent all
devkit uninstall --agent opencode   # Chỉ gỡ file trong .devkit-manifest.json, giữ nguyên skill cá nhân!
```

---

## Cách 2: Cài Từ Repo Bằng Script (`install.sh` / `install.ps1`)

### Windows (PowerShell)

```powershell
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
Set-Location DevKit-OpenCode

# Cài đầy đủ 28 skills + 10 commands cho OpenCode (Global)
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1

# Cài cho Antigravity hoặc Claude Code theo profile cụ thể
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent antigravity -SkillProfile all
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent claude -SkillProfile web -Scope Project -ProjectDir "D:\path\to\project"

# Dùng symlink (tự cập nhật khi git pull) hoặc xem trước bằng -DryRun
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -Symlink
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent all -DryRun

# Gỡ sạch an toàn
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -Uninstall
```

### Linux / macOS (Bash)

```bash
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
cd DevKit-OpenCode
chmod +x scripts/install.sh

# Cài toàn bộ cho OpenCode bằng symlink (git pull là tự cập nhật ngay)
./scripts/install.sh --agent opencode --profile all --symlink

# Cài cho nhiều agent cùng lúc (ví dụ: OpenCode + Claude + Cursor)
./scripts/install.sh --agent opencode,claude,cursor --profile web

# Cài riêng vào dự án
./scripts/install.sh --agent opencode --project /path/to/your-project --profile core

# Gỡ cài đặt an toàn
./scripts/install.sh --agent opencode --uninstall
```

---

## Cách 3: Cài Nhanh Skills Qua `npx skills`

```bash
npx skills add vuloc080611/DevKit-OpenCode --list
npx skills add vuloc080611/DevKit-OpenCode -a opencode -g
```

*(Lưu ý: `npx skills add` chỉ cài thư mục `skills/`, không cài slash commands, rules adapter hoặc `opencode.jsonc`.)*

---

## Cơ Chế Bảo Vệ Config Hiện Có (Non-Destructive Merge)

Khi chạy `devkit install` / `install.sh` / `install.ps1`:
1. **Tự động tạo backup** `*.bak.<YYYYMMDD-HHMMSS>` trước khi cập nhật bất kỳ file config nào đã tồn tại.
2. **File Markdown (`AGENTS.md`, `CLAUDE.md`, `.windsurfrules`):** DevKit chỉ ghi vào bên trong cặp đánh dấu `<!-- DEVKIT:START --> ... <!-- DEVKIT:END -->`, giữ nguyên 100% quy tắc cá nhân của bạn bên ngoài vùng đó. Khi chạy `--uninstall`, DevKit chỉ rút đúng block này ra.
3. **File `opencode.jsonc`:** DevKit giữ nguyên `"model"`, provider, MCP servers và quyền riêng của bạn — chỉ bổ sung các skill chưa có vào `permission.skill` và `"AGENTS.md"` vào `instructions`.
4. **Manifest tracking (`.devkit-manifest.json`):** Mọi file do DevKit cài đều được ghi nhận trong manifest nên `--uninstall` **không bao giờ xóa nhầm skill tự viết của bạn**.

---

## Danh Sách Profile (`--profile`)

| Profile | Số lượng | Phù hợp cho |
|---|---|---|
| `core` (`--core-only`) | 9 skills | Bắt đầu gọn nhẹ: `grill-me`, `project-planner`, `tdd-workflow`, `systematic-debugging`, `verification-before-done`, `code-review`, `security-review`, `git-commit`, `readme-generator` |
| `web` | 18 skills | Full-stack / Backend dev: `core` + `spec-writer`, `architecture-decision`, `incremental-implementation`, `performance-review`, `api-designer`, `database-schema`, `frontend-component`, `docker-setup`, `observability-logging`, `ci-cd-pipeline` |
| `student` | 10 skills | Sinh viên CNTT: nhóm kỷ luật cốt lõi + `dsa-explainer`, `leetcode-helper`, `assignment-helper` |
| `all` | 28 skills | Toàn bộ bộ kỹ năng v2.0 |
