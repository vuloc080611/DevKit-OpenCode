"""Cross-platform installer, uninstaller, status, and doctor operations."""

from __future__ import annotations

import datetime
import json
import os
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from devkit_cli import __version__
from devkit_cli.merger import (
    merge_markdown_block,
    merge_opencode_jsonc,
    remove_markdown_block,
    render_rules_payload,
    strip_jsonc_comments,
)
from devkit_cli.profiles import (
    PROFILES,
    SUPPORTED_AGENTS,
    AgentLayout,
    resolve_agent_layout,
    resolve_source_root,
)


@dataclass
class AgentInstallReport:
    agent: str
    skills_dir: Path
    installed_skills: list[str] = field(default_factory=list)
    installed_commands: list[str] = field(default_factory=list)
    link_mode: str = "copy"
    backups: list[str] = field(default_factory=list)
    actions: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def _timestamp() -> str:
    return datetime.datetime.now().strftime("%Y%m%d-%H%M%S")


def _backup_file(dst: Path, dry_run: bool, backups: list[str], actions: list[str]) -> None:
    if not dst.exists():
        return
    bak = Path(f"{dst}.bak.{_timestamp()}")
    backups.append(str(bak))
    actions.append(f"[backup] {dst} -> {bak}")
    if not dry_run:
        shutil.copy2(dst, bak)


def _remove_path(path: Path) -> None:
    """Safely remove a symlink, Windows junction, file, or directory tree."""
    if path.is_symlink():
        path.unlink()
        return
    if os.name == "nt" and path.is_dir():
        # Detect NTFS junction (os.path.isjunction in Python 3.12+ or reparse point)
        is_junction = getattr(os.path, "isjunction", None)
        if callable(is_junction) and is_junction(path):
            path.rmdir()
            return
    if path.is_dir():
        shutil.rmtree(path)
    elif path.exists():
        path.unlink()


def _install_dir_entry(
    src: Path,
    dst: Path,
    *,
    symlink: bool,
    dry_run: bool,
    warnings: list[str],
) -> str:
    """Install one skill directory via symlink, NTFS junction fallback, or copy."""
    if dry_run:
        return "symlink" if symlink else "copy"

    if dst.exists() or dst.is_symlink():
        _remove_path(dst)

    if symlink:
        try:
            os.symlink(src, dst, target_is_directory=True)
            return "symlink"
        except OSError:
            if os.name == "nt":
                proc = subprocess.run(
                    ["cmd", "/c", "mklink", "/J", str(dst), str(src)],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                if proc.returncode == 0 and dst.exists():
                    return "junction"
            warnings.append(
                f"Symlink unavailable for {dst.name} (falling back to copy; enable Windows Developer Mode for symlinks)."
            )

    shutil.copytree(src, dst)
    return "copy"


def expand_agents(agent_arg: str) -> list[str]:
    if agent_arg == "all":
        return list(SUPPORTED_AGENTS)
    parts = [p.strip().lower() for p in agent_arg.split(",") if p.strip()]
    if not parts:
        raise ValueError("Agent list cannot be empty.")
    for part in parts:
        if part not in SUPPORTED_AGENTS:
            raise ValueError(
                f"Unknown agent `{part}`. Supported: {', '.join(SUPPORTED_AGENTS)}, all"
            )
    return list(dict.fromkeys(parts))


def install_for_agent(
    agent: str,
    *,
    scope: str = "global",
    project_dir: Path | None = None,
    target_dir: Path | None = None,
    home_dir: Path | None = None,
    profile: str = "all",
    symlink: bool = False,
    dry_run: bool = False,
    skip_config: bool = False,
    include_commands: bool = True,
    source_root: Path | None = None,
) -> AgentInstallReport:
    """Install DevKit skills, commands, and non-destructive config for a single agent."""
    if profile not in PROFILES:
        raise ValueError(f"Unknown profile `{profile}`. Choose from: {', '.join(PROFILES)}")

    src_root = resolve_source_root(source_root)
    layout = resolve_agent_layout(
        agent,
        scope=scope,
        project_dir=project_dir,
        target_dir=target_dir,
        home_dir=home_dir,
    )
    report = AgentInstallReport(agent=agent, skills_dir=layout.skills_dir)

    desired_skills = list(PROFILES[profile])
    if not dry_run:
        layout.skills_dir.mkdir(parents=True, exist_ok=True)

    modes_used: set[str] = set()
    for skill in desired_skills:
        skill_src = src_root / "skills" / skill
        if not skill_src.is_dir():
            report.warnings.append(f"Skipping missing source skill `{skill}`")
            continue
        skill_dst = layout.skills_dir / skill
        mode = _install_dir_entry(
            skill_src,
            skill_dst,
            symlink=symlink,
            dry_run=dry_run,
            warnings=report.warnings,
        )
        modes_used.add(mode)
        report.installed_skills.append(skill)
        report.actions.append(f"[skill:{mode}] {skill} -> {skill_dst}")

    report.link_mode = "/".join(sorted(modes_used)) if modes_used else ("symlink" if symlink else "copy")

    # Install slash commands (OpenCode & Claude Code)
    commands_src = src_root / "commands"
    if include_commands and layout.commands_dir is not None and commands_src.is_dir():
        if not dry_run:
            layout.commands_dir.mkdir(parents=True, exist_ok=True)
        for cmd_file in sorted(commands_src.glob("*.md")):
            cmd_dst = layout.commands_dir / cmd_file.name
            report.installed_commands.append(cmd_file.name)
            report.actions.append(f"[command] {cmd_file.name} -> {cmd_dst}")
            if not dry_run:
                shutil.copy2(cmd_file, cmd_dst)

    # Install / non-destructively merge rules and JSONC config
    managed_rules_path: str | None = None
    managed_jsonc_path: str | None = None
    if not skip_config:
        agents_src = src_root / "AGENTS.md"
        if layout.rules_file is not None and agents_src.is_file():
            existing_rules = layout.rules_file.read_text(encoding="utf-8") if layout.rules_file.is_file() else None
            payload = render_rules_payload(agents_src.read_text(encoding="utf-8"), layout.rules_kind)
            merged_rules = merge_markdown_block(existing_rules, payload, layout.rules_kind)
            if existing_rules is not None and existing_rules != merged_rules:
                _backup_file(layout.rules_file, dry_run, report.backups, report.actions)
            action_tag = "merge" if existing_rules is not None else "write"
            report.actions.append(f"[rules:{action_tag}] {layout.rules_file}")
            managed_rules_path = str(layout.rules_file)
            if not dry_run:
                layout.rules_file.parent.mkdir(parents=True, exist_ok=True)
                layout.rules_file.write_text(merged_rules, encoding="utf-8")

        jsonc_src = src_root / "config" / "opencode.jsonc.example"
        if layout.jsonc_config is not None and jsonc_src.is_file():
            existing_cfg = layout.jsonc_config.read_text(encoding="utf-8") if layout.jsonc_config.is_file() else None
            template_cfg = jsonc_src.read_text(encoding="utf-8")
            merged_cfg, was_merged = merge_opencode_jsonc(
                existing_cfg, template_cfg, report.installed_skills
            )
            if existing_cfg is not None and existing_cfg != merged_cfg:
                _backup_file(layout.jsonc_config, dry_run, report.backups, report.actions)
            action_tag = "merge" if was_merged else "write"
            report.actions.append(f"[config:{action_tag}] {layout.jsonc_config}")
            managed_jsonc_path = str(layout.jsonc_config)
            if not dry_run:
                layout.jsonc_config.parent.mkdir(parents=True, exist_ok=True)
                layout.jsonc_config.write_text(merged_cfg, encoding="utf-8")

    # Write manifest for safe, surgical uninstall & status
    manifest = {
        "schemaVersion": 1,
        "devkitVersion": __version__,
        "agent": agent,
        "scope": scope,
        "profile": profile,
        "linkMode": report.link_mode,
        "installedAt": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "skillsDir": str(layout.skills_dir),
        "skills": report.installed_skills,
        "commandsDir": str(layout.commands_dir) if layout.commands_dir else None,
        "commands": report.installed_commands,
        "rulesFile": managed_rules_path,
        "rulesKind": layout.rules_kind,
        "jsoncConfig": managed_jsonc_path,
    }
    report.actions.append(f"[manifest] {layout.manifest_file}")
    if not dry_run:
        layout.manifest_file.parent.mkdir(parents=True, exist_ok=True)
        layout.manifest_file.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    return report


def uninstall_for_agent(
    agent: str,
    *,
    scope: str = "global",
    project_dir: Path | None = None,
    target_dir: Path | None = None,
    home_dir: Path | None = None,
    dry_run: bool = False,
) -> list[str]:
    """Surgically remove only files recorded in .devkit-manifest.json."""
    layout = resolve_agent_layout(
        agent,
        scope=scope,
        project_dir=project_dir,
        target_dir=target_dir,
        home_dir=home_dir,
    )
    actions: list[str] = []
    if not layout.manifest_file.is_file():
        actions.append(f"[skip] No DevKit manifest found for `{agent}` at {layout.manifest_file}")
        return actions

    manifest = json.loads(layout.manifest_file.read_text(encoding="utf-8"))
    skills_dir = Path(manifest.get("skillsDir", layout.skills_dir))
    for skill in manifest.get("skills", []):
        dst = skills_dir / skill
        if dst.exists() or dst.is_symlink():
            actions.append(f"[remove:skill] {dst}")
            if not dry_run:
                _remove_path(dst)

    cmd_dir_raw = manifest.get("commandsDir")
    if cmd_dir_raw:
        cmd_dir = Path(cmd_dir_raw)
        for cmd in manifest.get("commands", []):
            dst = cmd_dir / cmd
            if dst.exists() or dst.is_symlink():
                actions.append(f"[remove:command] {dst}")
                if not dry_run:
                    _remove_path(dst)

    rules_raw = manifest.get("rulesFile")
    rules_kind = manifest.get("rulesKind", layout.rules_kind)
    if rules_raw:
        rules_path = Path(rules_raw)
        if rules_path.is_file():
            if rules_kind == "cursor_mdc":
                actions.append(f"[remove:rules] {rules_path}")
                if not dry_run:
                    rules_path.unlink()
            else:
                remaining = remove_markdown_block(rules_path.read_text(encoding="utf-8"))
                if remaining is None:
                    actions.append(f"[remove:rules] {rules_path} (empty after removing DevKit block)")
                    if not dry_run:
                        rules_path.unlink()
                else:
                    actions.append(f"[clean:rules] Stripped DevKit block from {rules_path} (preserved user rules)")
                    if not dry_run:
                        rules_path.write_text(remaining, encoding="utf-8")

    actions.append(f"[remove:manifest] {layout.manifest_file}")
    if not dry_run:
        layout.manifest_file.unlink()

    return actions


def check_status_and_doctor(
    agents: list[str],
    *,
    scope: str = "global",
    project_dir: Path | None = None,
    target_dir: Path | None = None,
    home_dir: Path | None = None,
    run_doctor: bool = False,
) -> tuple[list[str], int]:
    """Inspect installed state and optionally run health diagnostics."""
    lines: list[str] = []
    issues = 0

    for agent in agents:
        layout: AgentLayout = resolve_agent_layout(
            agent,
            scope=scope,
            project_dir=project_dir,
            target_dir=target_dir,
            home_dir=home_dir,
        )
        if not layout.manifest_file.is_file():
            lines.append(f"- {agent}: not installed ({layout.manifest_file})")
            continue

        manifest = json.loads(layout.manifest_file.read_text(encoding="utf-8"))
        skills = manifest.get("skills", [])
        commands = manifest.get("commands", [])
        lines.append(
            f"- {agent}: v{manifest.get('devkitVersion', '?')} | profile={manifest.get('profile')} "
            f"| mode={manifest.get('linkMode')} | skills={len(skills)} | commands={len(commands)}"
        )

        if not run_doctor:
            continue

        skills_dir = Path(manifest.get("skillsDir", layout.skills_dir))
        missing = []
        broken_links = []
        for skill in skills:
            p = skills_dir / skill
            if p.is_symlink() and not p.exists():
                broken_links.append(skill)
            elif not (p / "SKILL.md").is_file():
                missing.append(skill)

        if broken_links:
            issues += 1
            lines.append(f"  [FAIL] Broken symlinks: {', '.join(broken_links)}")
        if missing:
            issues += 1
            lines.append(f"  [FAIL] Missing SKILL.md for: {', '.join(missing)}")

        jsonc_raw = manifest.get("jsoncConfig")
        if jsonc_raw:
            jpath = Path(jsonc_raw)
            if jpath.is_file():
                try:
                    json.loads(strip_jsonc_comments(jpath.read_text(encoding="utf-8")))
                    lines.append(f"  [OK]   Valid JSONC config: {jpath}")
                except json.JSONDecodeError as exc:
                    issues += 1
                    lines.append(f"  [FAIL] Invalid JSONC config at {jpath}: {exc}")

        if not broken_links and not missing:
            lines.append(f"  [OK]   All {len(skills)} installed skills verified intact.")

    return lines, issues


def inspect_status_and_doctor(
    agents: list[str],
    *,
    scope: str = "global",
    project_dir: Path | None = None,
    target_dir: Path | None = None,
    home_dir: Path | None = None,
    run_doctor: bool = False,
) -> dict[str, object]:
    """Return structured status/doctor diagnostics suitable for JSON output."""
    entries: list[dict[str, object]] = []
    issues = 0

    for agent in agents:
        layout: AgentLayout = resolve_agent_layout(
            agent,
            scope=scope,
            project_dir=project_dir,
            target_dir=target_dir,
            home_dir=home_dir,
        )
        if not layout.manifest_file.is_file():
            entries.append(
                {
                    "agent": agent,
                    "installed": False,
                    "manifestFile": str(layout.manifest_file),
                }
            )
            continue

        manifest = json.loads(layout.manifest_file.read_text(encoding="utf-8"))
        skills = list(manifest.get("skills", []))
        commands = list(manifest.get("commands", []))
        entry: dict[str, object] = {
            "agent": agent,
            "installed": True,
            "devkitVersion": manifest.get("devkitVersion", "?"),
            "profile": manifest.get("profile"),
            "linkMode": manifest.get("linkMode"),
            "skillsCount": len(skills),
            "commandsCount": len(commands),
            "manifestFile": str(layout.manifest_file),
        }

        if run_doctor:
            skills_dir = Path(manifest.get("skillsDir", layout.skills_dir))
            missing: list[str] = []
            broken_links: list[str] = []
            for skill in skills:
                p = skills_dir / skill
                if p.is_symlink() and not p.exists():
                    broken_links.append(skill)
                elif not (p / "SKILL.md").is_file():
                    missing.append(skill)

            agent_issues: list[str] = []
            if broken_links:
                issues += 1
                agent_issues.append(f"Broken symlinks: {', '.join(broken_links)}")
            if missing:
                issues += 1
                agent_issues.append(f"Missing SKILL.md: {', '.join(missing)}")

            jsonc_valid: bool | None = None
            jsonc_raw = manifest.get("jsoncConfig")
            if jsonc_raw:
                jpath = Path(jsonc_raw)
                if jpath.is_file():
                    try:
                        json.loads(strip_jsonc_comments(jpath.read_text(encoding="utf-8")))
                        jsonc_valid = True
                    except json.JSONDecodeError as exc:
                        issues += 1
                        jsonc_valid = False
                        agent_issues.append(f"Invalid JSONC config at {jpath}: {exc}")

            entry["healthy"] = len(agent_issues) == 0
            entry["brokenSymlinks"] = broken_links
            entry["missingSkills"] = missing
            entry["jsoncValid"] = jsonc_valid
            entry["issues"] = agent_issues

        entries.append(entry)

    return {
        "devkitVersion": __version__,
        "command": "doctor" if run_doctor else "status",
        "scope": scope,
        "issues": issues,
        "passed": issues == 0,
        "agents": entries,
    }
