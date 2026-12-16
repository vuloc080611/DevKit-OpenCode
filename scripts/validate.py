#!/usr/bin/env python3
"""Validate DevKit-OpenCode v2.0 repository structure, YAML frontmatter, skills, references, commands, profiles, config, and links."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from devkit_cli.merger import strip_jsonc_comments  # noqa: E402
from devkit_cli.profiles import ALL_SKILLS, PROFILES  # noqa: E402

REQUIRED_CORE_SKILLS = set(ALL_SKILLS)

NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", re.S)
FENCE_RE = re.compile(r"```.*?```", re.S)
INLINE_CODE_RE = re.compile(r"`[^`\n]+`")
LINK_RE = re.compile(r"\[[^\]]+\]\(([^)#]+)(?:#[^)]*)?\)")


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def parse_yaml_frontmatter(fm_text: str) -> dict[str, Any]:
    """Parse YAML frontmatter supporting multi-line scalars (>, >-, |, |-) and 1-level nested mappings.

    Uses PyYAML when installed, otherwise falls back to a strict zero-dependency parser.
    """
    try:
        import yaml  # type: ignore[import-not-found]

        loaded = yaml.safe_load(fm_text)
        if not isinstance(loaded, dict):
            raise ValueError("Frontmatter must be a YAML mapping")
        return loaded
    except ImportError:
        pass

    data: dict[str, Any] = {}
    lines = fm_text.splitlines()
    i = 0
    n = len(lines)

    while i < n:
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            i += 1
            continue
        if raw[0].isspace():
            raise ValueError(f"Unexpected indentation at frontmatter line {i + 1}: {raw!r}")
        if ":" not in raw:
            raise ValueError(f"Invalid YAML line {i + 1} (missing ':'): {raw!r}")

        key, rest = raw.split(":", 1)
        key = key.strip()
        rest = rest.strip()
        if not key:
            raise ValueError(f"Empty YAML key at line {i + 1}")

        # Multi-line block scalar (> , >- , | , |-)
        if rest in {">", ">-", "|", "|-"}:
            folded = rest.startswith(">")
            block_lines: list[str] = []
            i += 1
            while i < n and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                block_lines.append(lines[i].strip())
                i += 1
            text = (" ".join(part for part in block_lines if part)) if folded else "\n".join(block_lines).strip()
            data[key] = text
            continue

        # Nested mapping or list block
        if rest == "":
            nested_map: dict[str, str] = {}
            nested_list: list[str] = []
            i += 1
            while i < n and (lines[i].startswith(" ") or lines[i].startswith("\t") or not lines[i].strip()):
                sub = lines[i].strip()
                if not sub or sub.startswith("#"):
                    i += 1
                    continue
                if sub.startswith("- "):
                    nested_list.append(_unquote(sub[2:]))
                elif ":" in sub:
                    sk, sv = sub.split(":", 1)
                    nested_map[sk.strip()] = _unquote(sv)
                else:
                    raise ValueError(f"Malformed nested YAML line {i + 1}: {lines[i]!r}")
                i += 1
            data[key] = nested_list if nested_list and not nested_map else nested_map
            continue

        data[key] = _unquote(rest)
        i += 1

    return data


def check_markdown_links(md_file: Path, errors: list[str], root: Path | None = None) -> None:
    """Verify relative links outside fenced and inline code resolve to existing paths."""
    base_root = root or ROOT
    content = FENCE_RE.sub("", md_file.read_text(encoding="utf-8"))
    content = INLINE_CODE_RE.sub("", content)
    for target in LINK_RE.findall(content):
        target = target.strip()
        if not target or target.startswith(("http://", "https://", "mailto:")):
            continue
        resolved = (md_file.parent / target).resolve()
        if not resolved.exists():
            try:
                rel = md_file.relative_to(base_root)
            except ValueError:
                rel = md_file
            errors.append(f"{rel}: broken relative link `{target}`")


def validate_skills(errors: list[str], root: Path | None = None) -> list[str]:
    base_root = root or ROOT
    skills_dir = base_root / "skills"
    if not skills_dir.is_dir():
        errors.append("Missing skills/ directory")
        return []

    discovered = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
    if root is None:
        missing_core = REQUIRED_CORE_SKILLS - set(discovered)
        if missing_core:
            errors.append(f"Missing required skills: {sorted(missing_core)}")
        extra_unregistered = set(discovered) - REQUIRED_CORE_SKILLS
        if extra_unregistered:
            errors.append(f"Skills missing from devkit_cli/profiles.py ALL_SKILLS: {sorted(extra_unregistered)}")

    for skill in discovered:
        if not NAME_RE.match(skill) or len(skill) > 64:
            errors.append(f"skills/{skill}: directory name must match ^[a-z0-9]+(-[a-z0-9]+)*$ and <= 64 chars")

        md_path = skills_dir / skill / "SKILL.md"
        if not md_path.is_file():
            errors.append(f"skills/{skill}: missing SKILL.md")
            continue

        text = md_path.read_text(encoding="utf-8")
        match = FRONTMATTER_RE.match(text)
        if not match:
            errors.append(f"skills/{skill}/SKILL.md: missing or malformed YAML frontmatter")
            continue

        fm_text, body = match.group(1), match.group(2)
        try:
            fm = parse_yaml_frontmatter(fm_text)
        except ValueError as exc:
            errors.append(f"skills/{skill}/SKILL.md: invalid YAML frontmatter ({exc})")
            continue

        fm_name = str(fm.get("name", "")).strip()
        fm_desc = str(fm.get("description", "")).strip()
        fm_compat = str(fm.get("compatibility", "")).strip()

        if fm_name != skill:
            errors.append(f"skills/{skill}/SKILL.md: frontmatter `name` ({fm_name!r}) does not match directory `{skill}`")

        if not (1 <= len(fm_desc) <= 1024):
            errors.append(f"skills/{skill}/SKILL.md: `description` length {len(fm_desc)} outside 1..1024")

        if "opencode" not in fm_compat.lower():
            errors.append(f"skills/{skill}/SKILL.md: `compatibility` must include opencode")

        if "## Step-by-Step" not in body and "## Mandatory" not in body:
            errors.append(f"skills/{skill}/SKILL.md: missing Step-by-Step / Mandatory workflow section")
        if "## Anti-Patterns" not in body:
            errors.append(f"skills/{skill}/SKILL.md: missing Anti-Patterns section")
        if "## Grounded In" not in body:
            errors.append(f"skills/{skill}/SKILL.md: missing `## Grounded In` canonical references section")
        if "## Examples" not in body:
            errors.append(f"skills/{skill}/SKILL.md: missing Examples section")

        line_count = len(text.splitlines())
        if line_count > 500:
            errors.append(f"skills/{skill}/SKILL.md: {line_count} lines exceeds 500-line lean budget")

        check_markdown_links(md_path, errors, root=base_root)

        refs_dir = skills_dir / skill / "references"
        ref_files = sorted(refs_dir.glob("*.md")) if refs_dir.is_dir() else []
        if not ref_files:
            errors.append(f"skills/{skill}: missing deep reference markdown file under references/")
        else:
            for ref_md in ref_files:
                check_markdown_links(ref_md, errors, root=base_root)

    return discovered


def validate_commands(
    skills: list[str],
    errors: list[str],
    commands_dir: Path | None = None,
) -> list[str]:
    commands_dir = commands_dir or (ROOT / "commands")
    if not commands_dir.is_dir():
        return []

    known_skills = set(skills)
    cmds = sorted(p for p in commands_dir.glob("*.md") if p.is_file())
    for cmd_path in cmds:
        text = cmd_path.read_text(encoding="utf-8")
        match = FRONTMATTER_RE.match(text)
        if not match:
            errors.append(f"commands/{cmd_path.name}: missing or malformed YAML frontmatter")
            continue
        fm_text, body = match.group(1), match.group(2)
        try:
            fm = parse_yaml_frontmatter(fm_text)
        except ValueError as exc:
            errors.append(f"commands/{cmd_path.name}: invalid YAML frontmatter ({exc})")
            continue

        fm_desc = str(fm.get("description", "")).strip()
        fm_agent = str(fm.get("agent", "")).strip()

        if not fm_desc:
            errors.append(f"commands/{cmd_path.name}: missing frontmatter `description`")
        if fm_agent and fm_agent not in {"build", "plan"}:
            errors.append(f"commands/{cmd_path.name}: invalid `agent` `{fm_agent}`")
        if not body.strip():
            errors.append(f"commands/{cmd_path.name}: empty prompt template body")
        elif known_skills:
            referenced = set(re.findall(r"`([a-z0-9-]+)`", body))
            if not (referenced & known_skills):
                errors.append(
                    f"commands/{cmd_path.name}: must reference at least one valid skill name in backticks"
                )

    return [p.stem for p in cmds]


def validate_profiles(skills: list[str], errors: list[str]) -> None:
    known = set(skills)
    for profile_name, members in PROFILES.items():
        unknown = set(members) - known
        if unknown:
            errors.append(f"devkit_cli/profiles.py: profile `{profile_name}` references unknown skills: {sorted(unknown)}")
        if len(members) != len(set(members)):
            errors.append(f"devkit_cli/profiles.py: profile `{profile_name}` contains duplicate skill names")


def validate_config(skills: list[str], errors: list[str]) -> None:
    jsonc_path = ROOT / "config" / "opencode.jsonc.example"
    if not jsonc_path.is_file():
        errors.append("Missing config/opencode.jsonc.example")
        return

    try:
        cfg = json.loads(strip_jsonc_comments(jsonc_path.read_text(encoding="utf-8")))
    except json.JSONDecodeError as exc:
        errors.append(f"config/opencode.jsonc.example: invalid JSONC ({exc})")
        return

    skill_perms = cfg.get("permission", {}).get("skill", {})
    missing = set(skills) - set(skill_perms.keys())
    if missing:
        errors.append(f"config/opencode.jsonc.example: missing skills under permission.skill: {sorted(missing)}")


def validate_docs(skills: list[str], errors: list[str]) -> None:
    for rel in ["AGENTS.md", "README.md", "README.en.md", "INSTALL.md", "INSTALL.en.md", "LICENSE", "docs/SOURCES.md"]:
        if not (ROOT / rel).is_file():
            errors.append(f"Missing required documentation file: {rel}")

    for ref_doc in ["AGENTS.md", "docs/SOURCES.md"]:
        doc_path = ROOT / ref_doc
        if doc_path.is_file():
            doc_text = doc_path.read_text(encoding="utf-8")
            for skill in skills:
                if f"`{skill}`" not in doc_text:
                    errors.append(f"{ref_doc}: missing skill reference `{skill}`")

    doc_candidates = [
        ROOT / "README.md",
        ROOT / "README.en.md",
        ROOT / "INSTALL.md",
        ROOT / "INSTALL.en.md",
        ROOT / "CONTRIBUTING.md",
        ROOT / "CHANGELOG.md",
    ]
    if (ROOT / "docs").is_dir():
        doc_candidates.extend(sorted((ROOT / "docs").glob("*.md")))

    for doc in doc_candidates:
        if doc.is_file():
            check_markdown_links(doc, errors)


def main() -> int:
    errors: list[str] = []
    skills = validate_skills(errors)
    commands = validate_commands(skills, errors)
    validate_profiles(skills, errors)
    validate_config(skills, errors)
    validate_docs(skills, errors)

    if errors:
        print("VALIDATION FAILED:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(
        f"VALIDATION PASSED: {len(skills)} skills (with references), {len(commands)} commands, "
        f"{len(PROFILES)} profiles, AGENTS.md, docs/SOURCES.md, opencode.jsonc.example, and all Markdown links verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
