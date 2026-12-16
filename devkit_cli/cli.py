"""Command-line entrypoint for DevKit-OpenCode v2.0."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from devkit_cli import __version__
from devkit_cli.installer import (
    check_status_and_doctor,
    expand_agents,
    install_for_agent,
    uninstall_for_agent,
)
from devkit_cli.profiles import PROFILES, SUPPORTED_AGENTS


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devkit",
        description=(
            "DevKit-OpenCode v2.0 — Multi-Agent Engineering Skills & Commands CLI "
            "(OpenCode, Claude Code, Cursor, Antigravity, Windsurf, Codex)."
        ),
    )
    parser.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="command", required=True)

    # install
    p_install = sub.add_parser("install", help="Install skills, commands, and non-destructive rules/config")
    p_install.add_argument(
        "--agent",
        default="opencode",
        help=f"Target AI agent(s): {', '.join(SUPPORTED_AGENTS)}, comma-separated, or 'all' (default: opencode)",
    )
    p_install.add_argument("--scope", choices=("global", "project"), default="global")
    p_install.add_argument("--project-dir", type=Path, default=None, help="Project directory (for --scope project)")
    p_install.add_argument("--target", type=Path, default=None, help="Custom target directory (overrides scope)")
    p_install.add_argument(
        "--profile",
        choices=tuple(PROFILES.keys()),
        default="all",
        help="Skill profile to install (default: all)",
    )
    p_install.add_argument("--core-only", action="store_true", help="Alias for --profile core")
    p_install.add_argument("--symlink", action="store_true", help="Symlink skills to repo for instant git-pull updates")
    p_install.add_argument("--dry-run", action="store_true", help="Preview actions without modifying files")
    p_install.add_argument("--skip-config", action="store_true", help="Do not touch AGENTS.md / opencode.jsonc / rules")
    p_install.add_argument("--no-commands", action="store_true", help="Do not install custom slash commands")

    # uninstall
    p_uninstall = sub.add_parser("uninstall", help="Surgically uninstall DevKit files tracked by manifest")
    p_uninstall.add_argument("--agent", default="opencode", help="Target AI agent(s) or 'all'")
    p_uninstall.add_argument("--scope", choices=("global", "project"), default="global")
    p_uninstall.add_argument("--project-dir", type=Path, default=None)
    p_uninstall.add_argument("--target", type=Path, default=None)
    p_uninstall.add_argument("--dry-run", action="store_true")

    # status
    p_status = sub.add_parser("status", help="Show installed DevKit agents, profiles, and versions")
    p_status.add_argument("--agent", default="all", help="Agent(s) to inspect (default: all)")
    p_status.add_argument("--scope", choices=("global", "project"), default="global")
    p_status.add_argument("--project-dir", type=Path, default=None)
    p_status.add_argument("--target", type=Path, default=None)

    # doctor
    p_doctor = sub.add_parser("doctor", help="Verify installed skills, symlinks, and JSONC config health")
    p_doctor.add_argument("--agent", default="all", help="Agent(s) to check (default: all)")
    p_doctor.add_argument("--scope", choices=("global", "project"), default="global")
    p_doctor.add_argument("--project-dir", type=Path, default=None)
    p_doctor.add_argument("--target", type=Path, default=None)

    # list
    p_list = sub.add_parser("list", help="List available skills in a profile")
    p_list.add_argument("--profile", choices=tuple(PROFILES.keys()), default="all")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "list":
        skills = PROFILES[args.profile]
        print(f"Profile `{args.profile}` ({len(skills)} skills):")
        for idx, name in enumerate(skills, start=1):
            print(f"  {idx:2d}. {name}")
        return 0

    try:
        agents = expand_agents(args.agent)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    if args.command == "install":
        profile = "core" if args.core_only else args.profile
        prefix = "[DRY-RUN] " if args.dry_run else ""
        for agent in agents:
            report = install_for_agent(
                agent,
                scope=args.scope,
                project_dir=args.project_dir,
                target_dir=args.target,
                profile=profile,
                symlink=args.symlink,
                dry_run=args.dry_run,
                skip_config=args.skip_config,
                include_commands=not args.no_commands,
            )
            print(
                f"{prefix}[{agent}] Installed {len(report.installed_skills)} skill(s) "
                f"({report.link_mode}), {len(report.installed_commands)} command(s) -> {report.skills_dir}"
            )
            for warn in report.warnings:
                print(f"  [warn] {warn}", file=sys.stderr)
            if args.dry_run:
                for act in report.actions:
                    print(f"  {act}")
        return 0

    if args.command == "uninstall":
        prefix = "[DRY-RUN] " if args.dry_run else ""
        for agent in agents:
            actions = uninstall_for_agent(
                agent,
                scope=args.scope,
                project_dir=args.project_dir,
                target_dir=args.target,
                dry_run=args.dry_run,
            )
            print(f"{prefix}[{agent}] Uninstall summary:")
            for act in actions:
                print(f"  {act}")
        return 0

    if args.command in {"status", "doctor"}:
        lines, issues = check_status_and_doctor(
            agents,
            scope=args.scope,
            project_dir=args.project_dir,
            target_dir=args.target,
            run_doctor=(args.command == "doctor"),
        )
        for line in lines:
            print(line)
        return 1 if issues > 0 else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
