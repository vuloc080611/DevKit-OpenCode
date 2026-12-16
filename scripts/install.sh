#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"

SCOPE="global"
PROJECT_DIR="$(pwd)"
CUSTOM_TARGET=""
AGENT="opencode"
PROFILE="all"
CORE_ONLY=false
SYMLINK=false
DRY_RUN=false
UNINSTALL=false
SKIP_CONFIG=false
INCLUDE_COMMANDS=true

CORE_SKILLS=(
  "grill-me"
  "project-planner"
  "systematic-debugging"
  "verification-before-done"
  "tdd-workflow"
  "code-review"
  "security-review"
  "git-commit"
  "readme-generator"
)

usage() {
  cat <<'EOF'
Usage: ./scripts/install.sh [OPTIONS]

Install or uninstall DevKit-OpenCode v2.0 skills, slash commands, and non-destructive rules/config.

Options:
  --agent AGENT       Target AI agent: opencode, claude, cursor, antigravity, windsurf, codex, or all (default: opencode)
  --profile PROFILE   Skill profile: all, core, web, student (default: all)
  --global            Install globally (default)
  --project [DIR]     Install into project DIR
  --target DIR        Install into custom directory DIR (useful for testing)
  --core-only         Alias for --profile core (9 core discipline skills)
  --symlink           Symlink skills to repo for instant git-pull updates
  --dry-run           Preview actions without modifying files
  --uninstall         Surgically remove DevKit-managed files tracked in .devkit-manifest.json
  --skip-config       Do not write/merge AGENTS.md, CLAUDE.md, rules, or opencode.jsonc
  --no-commands       Do not install commands/*.md
  -h, --help          Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --agent)
      [[ $# -lt 2 ]] && { echo "Missing value for --agent" >&2; exit 1; }
      AGENT="$2"
      shift 2
      ;;
    --profile)
      [[ $# -lt 2 ]] && { echo "Missing value for --profile" >&2; exit 1; }
      PROFILE="$2"
      shift 2
      ;;
    --global)
      SCOPE="global"
      shift
      ;;
    --project)
      SCOPE="project"
      if [[ $# -gt 1 && ! "$2" =~ ^- ]]; then
        PROJECT_DIR="$2"
        shift 2
      else
        shift
      fi
      ;;
    --target)
      [[ $# -lt 2 ]] && { echo "Missing value for --target" >&2; exit 1; }
      CUSTOM_TARGET="$2"
      shift 2
      ;;
    --core-only)
      CORE_ONLY=true
      PROFILE="core"
      shift
      ;;
    --symlink)
      SYMLINK=true
      shift
      ;;
    --dry-run)
      DRY_RUN=true
      shift
      ;;
    --uninstall)
      UNINSTALL=true
      shift
      ;;
    --skip-config)
      SKIP_CONFIG=true
      shift
      ;;
    --no-commands)
      INCLUDE_COMMANDS=false
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage
      exit 1
      ;;
  esac
done

PYTHON_BIN=""
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
fi

if [[ -n "$PYTHON_BIN" && -d "$REPO_ROOT/devkit_cli" ]]; then
  PY_ARGS=()
  if [[ "$UNINSTALL" == true ]]; then
    PY_ARGS+=("uninstall" "--agent" "$AGENT" "--scope" "$SCOPE")
  else
    PY_ARGS+=("install" "--agent" "$AGENT" "--scope" "$SCOPE" "--profile" "$PROFILE")
    [[ "$SYMLINK" == true ]] && PY_ARGS+=("--symlink")
    [[ "$SKIP_CONFIG" == true ]] && PY_ARGS+=("--skip-config")
    [[ "$INCLUDE_COMMANDS" == false ]] && PY_ARGS+=("--no-commands")
  fi
  [[ "$SCOPE" == "project" ]] && PY_ARGS+=("--project-dir" "$PROJECT_DIR")
  [[ -n "$CUSTOM_TARGET" ]] && PY_ARGS+=("--target" "$CUSTOM_TARGET")
  [[ "$DRY_RUN" == true ]] && PY_ARGS+=("--dry-run")

  PYTHONPATH="$REPO_ROOT${PYTHONPATH:+:$PYTHONPATH}" exec "$PYTHON_BIN" -m devkit_cli "${PY_ARGS[@]}"
fi

# Standalone fallback (when Python 3 is unavailable) — supports OpenCode install
if [[ "$AGENT" != "opencode" || "$UNINSTALL" == true ]]; then
  echo "Python 3.10+ is required for multi-agent ($AGENT) or --uninstall mode." >&2
  exit 1
fi

if [[ -n "$CUSTOM_TARGET" ]]; then
  SKILLS_DEST="$CUSTOM_TARGET/skills"
  COMMANDS_DEST="$CUSTOM_TARGET/commands"
  CONFIG_ROOT="$CUSTOM_TARGET"
elif [[ "$SCOPE" == "project" ]]; then
  SKILLS_DEST="$PROJECT_DIR/.opencode/skills"
  COMMANDS_DEST="$PROJECT_DIR/.opencode/commands"
  CONFIG_ROOT="$PROJECT_DIR"
else
  SKILLS_DEST="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"
  COMMANDS_DEST="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/commands"
  CONFIG_ROOT="${XDG_CONFIG_HOME:-$HOME/.config}/opencode"
fi

backup_and_copy() {
  local src="$1"
  local dst="$2"
  local ts
  ts="$(date +%Y%m%d-%H%M%S)"
  if [[ "$DRY_RUN" == true ]]; then
    echo "[dry-run] copy $src -> $dst"
    return
  fi
  if [[ -e "$dst" ]]; then
    cp "$dst" "${dst}.bak.${ts}"
    echo "[backup] $dst -> ${dst}.bak.${ts}"
  fi
  cp "$src" "$dst"
  echo "[copy]   $dst"
}

[[ "$DRY_RUN" == false ]] && mkdir -p "$SKILLS_DEST"

installed_skills=0
install_one_skill() {
  local src="$1"
  local name="$2"
  local dst="$SKILLS_DEST/$name"
  if [[ "$DRY_RUN" == true ]]; then
    echo "[dry-run] install skill $name -> $dst"
  else
    rm -rf "$dst"
    if [[ "$SYMLINK" == true ]]; then
      ln -s "$src" "$dst"
    else
      cp -R "$src" "$dst"
    fi
  fi
  installed_skills=$((installed_skills + 1))
}

if [[ "$CORE_ONLY" == true || "$PROFILE" == "core" ]]; then
  for skill in "${CORE_SKILLS[@]}"; do
    install_one_skill "$REPO_ROOT/skills/$skill" "$skill"
  done
else
  for skill_dir in "$REPO_ROOT"/skills/*/; do
    skill_name="$(basename "$skill_dir")"
    install_one_skill "${skill_dir%/}" "$skill_name"
  done
fi
echo "[skills] Installed $installed_skills skill(s) into $SKILLS_DEST"

installed_cmds=0
if [[ "$INCLUDE_COMMANDS" == true && -d "$REPO_ROOT/commands" ]]; then
  [[ "$DRY_RUN" == false ]] && mkdir -p "$COMMANDS_DEST"
  for cmd_file in "$REPO_ROOT"/commands/*.md; do
    if [[ "$DRY_RUN" == true ]]; then
      echo "[dry-run] copy $cmd_file -> $COMMANDS_DEST/$(basename "$cmd_file")"
    else
      cp "$cmd_file" "$COMMANDS_DEST/$(basename "$cmd_file")"
    fi
    installed_cmds=$((installed_cmds + 1))
  done
  echo "[cmds]   Installed $installed_cmds slash command(s) into $COMMANDS_DEST"
fi

if [[ "$SKIP_CONFIG" == false ]]; then
  [[ "$DRY_RUN" == false ]] && mkdir -p "$CONFIG_ROOT"
  backup_and_copy "$REPO_ROOT/AGENTS.md" "$CONFIG_ROOT/AGENTS.md"
  backup_and_copy "$REPO_ROOT/config/opencode.jsonc.example" "$CONFIG_ROOT/opencode.jsonc"
fi

echo "Done! Launch OpenCode and verify with /verify or ask which skills are loaded."
