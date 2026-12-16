# Installation Guide — `devkit-opencode` v2.0

[Tiếng Việt](INSTALL.md) | **English**

This guide explains how to install **28 Agent Skills** (with 28 companion `references/` playbooks), **10 Custom Slash Commands**, and non-destructive rules/config across **6 AI Coding Agents**: **OpenCode, Claude Code, Cursor, Antigravity, Windsurf, and Codex CLI**.

---

## Prerequisites

- **Python 3.10+** (recommended for the zero-dependency `devkit` CLI, multi-agent adapters, `--uninstall`, `doctor`, and non-destructive config merge).
- **Git** (if cloning from source or using `--symlink`).

---

## Option 1: 1-Command Install via `pipx` (Recommended)

```bash
# Install the CLI globally straight from GitHub
pipx install git+https://github.com/vuloc080611/DevKit-OpenCode.git

# Inspect available skill profiles (all | core | web | student)
devkit list --profile core
devkit list --profile web
devkit list --profile student

# Install for OpenCode globally (~/.config/opencode/)
devkit install --agent opencode --profile all

# Install for Claude Code, Cursor, Antigravity, Windsurf, Codex, or all 6 agents
devkit install --agent claude --profile web
devkit install --agent cursor --scope project
devkit install --agent antigravity --profile all
devkit install --agent all --dry-run   # Preview actions without touching disk
```

### Health Check & Surgical Uninstall

```bash
devkit status --agent all
devkit doctor --agent all
devkit uninstall --agent opencode   # Removes only manifest-tracked files; preserves personal skills!
```

---

## Option 2: Cross-OS Scripts from a Git Clone

### Linux / macOS (Bash)

```bash
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
cd DevKit-OpenCode
chmod +x scripts/install.sh

# Install for OpenCode with symlinks (git pull updates skills immediately)
./scripts/install.sh --agent opencode --profile all --symlink

# Install for multiple agents at once
./scripts/install.sh --agent opencode,claude,cursor --profile web

# Project-local installation
./scripts/install.sh --agent opencode --project /path/to/your-repo --profile core

# Surgical uninstall
./scripts/install.sh --agent opencode --uninstall
```

### Windows (PowerShell)

```powershell
git clone https://github.com/vuloc080611/DevKit-OpenCode.git
Set-Location DevKit-OpenCode

# Global OpenCode install (all 28 skills + 10 commands)
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1

# Install for Antigravity or Claude Code
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent antigravity -SkillProfile all
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent claude -SkillProfile web -Scope Project -ProjectDir "D:\path\to\project"

# Symlink mode (falls back cleanly to NTFS junction/copy if Developer Mode is off) or DryRun
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -Symlink
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent all -DryRun

# Surgical uninstall
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1 -Agent opencode -Uninstall
```

---

## Option 3: Quick Skills-Only Install via `npx skills`

```bash
npx skills add vuloc080611/DevKit-OpenCode --list
npx skills add vuloc080611/DevKit-OpenCode -a opencode -g
```

*(Note: `npx skills add` installs `skills/` only; use `devkit` or `scripts/install.*` to also install `commands/`, rules adapters, and `opencode.jsonc`.)*

---

## Safety Guarantees (Non-Destructive Merge & Manifest)

1. **Automatic Backups:** Existing rule/config files are backed up to `<file>.bak.<YYYYMMDD-HHMMSS>` before any modification.
2. **Marker-Bounded Rules Merge:** For `AGENTS.md`, `CLAUDE.md`, and `.windsurfrules`, DevKit writes only inside `<!-- DEVKIT:START --> ... <!-- DEVKIT:END -->`, keeping all your custom repo instructions intact. Uninstalling strips only that block.
3. **JSONC Deep Merge (`opencode.jsonc`):** Preserves your `model`, providers, MCP servers, and custom permissions while adding missing `permission.skill` entries and `"AGENTS.md"` to `instructions`.
4. **Manifest-Tracked Uninstall (`.devkit-manifest.json`):** `devkit uninstall` removes only skills/commands installed by DevKit — your own custom skills are never touched.

---

## Skill Profiles (`--profile`)

| Profile | Count | Best For |
|---|---|---|
| `core` (`--core-only`) | 9 skills | Lean high-discipline core (`grill-me`, `project-planner`, `tdd-workflow`, `systematic-debugging`, `verification-before-done`, `code-review`, `security-review`, `git-commit`, `readme-generator`) |
| `web` | 18 skills | Full-stack & backend engineering (`core` + specs, ADRs, API, DB, frontend, Docker, observability, CI/CD, performance, incremental delivery) |
| `student` | 10 skills | CS / Software Engineering students (core discipline + `dsa-explainer`, `leetcode-helper`, `assignment-helper`) |
| `all` | 28 skills | Complete v2.0 catalog |
