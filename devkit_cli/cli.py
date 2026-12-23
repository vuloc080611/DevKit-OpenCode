"""Command-line entrypoint for DevKit-OpenCode v2.0."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from devkit_cli import __version__
from devkit_cli.catalog import get_skill_metadata, search_skills
from devkit_cli.installer import (
    check_status_and_doctor,
    expand_agents,
    inspect_status_and_doctor,
    install_for_agent,
    uninstall_for_agent,
)
from devkit_cli.profiles import PROFILE_DESCRIPTIONS, PROFILES, SUPPORTED_AGENTS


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
    p_status.add_argument("--json", action="store_true", help="Output status report as JSON")

    # doctor
    p_doctor = sub.add_parser("doctor", help="Verify installed skills, symlinks, and JSONC config health")
    p_doctor.add_argument("--agent", default="all", help="Agent(s) to check (default: all)")
    p_doctor.add_argument("--scope", choices=("global", "project"), default="global")
    p_doctor.add_argument("--project-dir", type=Path, default=None)
    p_doctor.add_argument("--target", type=Path, default=None)
    p_doctor.add_argument("--json", action="store_true", help="Output doctor diagnostics as JSON")

    # profiles
    p_profiles = sub.add_parser("profiles", help="List all skill profiles with descriptions and counts")
    p_profiles.add_argument("--json", action="store_true", help="Output profiles as JSON")

    # list
    p_list = sub.add_parser("list", help="List available skills in a profile")
    p_list.add_argument("--profile", choices=tuple(PROFILES.keys()), default="all")
    p_list.add_argument("--json", action="store_true", help="Output skill list as JSON")

    # search
    p_search = sub.add_parser("search", help="Search DevKit skills by keyword")
    p_search.add_argument("query", help="Keyword(s) to search across skill names, descriptions, and bodies")
    p_search.add_argument(
        "--profile",
        choices=tuple(PROFILES.keys()),
        default=None,
        help="Optional profile filter",
    )
    p_search.add_argument("--json", action="store_true", help="Output search results as JSON")

    # show
    p_show = sub.add_parser("show", help="Inspect a skill's metadata, sections, or raw SKILL.md")
    p_show.add_argument("skill", help="Skill name (e.g. tdd-workflow, security-review)")
    p_show.add_argument("--raw", action="store_true", help="Print full SKILL.md body")
    p_show.add_argument("--json", action="store_true", help="Output skill details as JSON")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "profiles":
        if args.json:
            payload = {
                "count": len(PROFILES),
                "profiles": [
                    {
                        "name": name,
                        "count": len(members),
                        "description": PROFILE_DESCRIPTIONS.get(name, ""),
                        "skills": list(members),
                    }
                    for name, members in PROFILES.items()
                ],
            }
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 0
        print(f"Available DevKit profiles ({len(PROFILES)}):")
        for name, members in PROFILES.items():
            desc = PROFILE_DESCRIPTIONS.get(name, "")
            print(f"  - {name:<10} ({len(members):2d} skills)  {desc}")
        return 0

    if args.command == "list":
        skills = PROFILES[args.profile]
        if args.json:
            print(
                json.dumps(
                    {"profile": args.profile, "count": len(skills), "skills": list(skills)},
                    indent=2,
                )
            )
            return 0
        print(f"Profile `{args.profile}` ({len(skills)} skills):")
        for idx, name in enumerate(skills, start=1):
            print(f"  {idx:2d}. {name}")
        return 0

    if args.command == "search":
        matches = search_skills(args.query, profile=args.profile)
        if args.json:
            print(
                json.dumps(
                    {
                        "query": args.query,
                        "profile": args.profile,
                        "count": len(matches),
                        "results": [m.to_dict() for m in matches],
                    },
                    indent=2,
                    ensure_ascii=False,
                )
            )
            return 0
        if not matches:
            print(f"No skills matched {args.query!r}.")
            return 0
        print(f"Found {len(matches)} skill(s) matching {args.query!r}:")
        for item in matches:
            desc = item.description or "(no description)"
            if len(desc) > 96:
                desc = desc[:93].rstrip() + "..."
            print(f"  - {item.name:<28} {desc}")
        return 0

    if args.command == "show":
        item = get_skill_metadata(args.skill)
        if item is None:
            print(f"Error: unknown skill `{args.skill}`. Run `devkit list` to view available skills.", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(item.to_dict(include_body=args.raw), indent=2, ensure_ascii=False))
            return 0
        if args.raw:
            print(item.path.read_text(encoding="utf-8"))
            return 0
        print(f"Skill      : {item.name}")
        print(f"Description: {item.description or '-'}")
        print(f"Profiles   : {', '.join(item.profiles)}")
        print(f"Words      : {item.word_count}")
        print(f"Path       : {item.path}")
        if item.headings:
            print("Sections   :")
            for heading in item.headings[:10]:
                print(f"  - {heading}")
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
        run_doctor = args.command == "doctor"
        if args.json:
            payload = inspect_status_and_doctor(
                agents,
                scope=args.scope,
                project_dir=args.project_dir,
                target_dir=args.target,
                run_doctor=run_doctor,
            )
            print(json.dumps(payload, indent=2, ensure_ascii=False))
            return 1 if int(payload["issues"]) > 0 else 0  # type: ignore[arg-type]
        lines, issues = check_status_and_doctor(
            agents,
            scope=args.scope,
            project_dir=args.project_dir,
            target_dir=args.target,
            run_doctor=run_doctor,
        )
        for line in lines:
            print(line)
        return 1 if issues > 0 else 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
