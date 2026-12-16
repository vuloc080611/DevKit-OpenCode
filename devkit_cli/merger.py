"""Non-destructive config and rule-file merging helpers."""

from __future__ import annotations

import json
import re

START_MARKER = "<!-- DEVKIT:START -->"
END_MARKER = "<!-- DEVKIT:END -->"
_BLOCK_RE = re.compile(
    re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
    re.S,
)


def strip_jsonc_comments(raw: str) -> str:
    """Strip // line comments and /* */ block comments outside JSON string literals."""
    out: list[str] = []
    i = 0
    n = len(raw)
    in_string = False
    escaped = False

    while i < n:
        ch = raw[i]
        if in_string:
            out.append(ch)
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
            i += 1
            continue

        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
        elif raw.startswith("//", i):
            while i < n and raw[i] != "\n":
                i += 1
        elif raw.startswith("/*", i):
            end = raw.find("*/", i + 2)
            i = n if end == -1 else end + 2
        else:
            out.append(ch)
            i += 1

    return "".join(out)


def render_rules_payload(agents_md: str, rules_kind: str) -> str:
    """Adapt AGENTS.md into the target agent's native rules format."""
    body = agents_md.strip()
    if rules_kind == "cursor_mdc":
        return (
            "---\n"
            "description: DevKit Engineering Discipline & Multi-Skill Routing Guide\n"
            "alwaysApply: true\n"
            "---\n\n"
            f"{START_MARKER}\n{body}\n{END_MARKER}\n"
        )
    if rules_kind == "claude_md":
        note = (
            "<!-- Installed by DevKit-OpenCode v2.0 for Claude Code. "
            "Skills live in .claude/skills/ (project) or ~/.claude/skills/ (global). -->\n\n"
        )
        return f"{START_MARKER}\n{note}{body}\n{END_MARKER}\n"
    if rules_kind == "windsurfrules":
        note = (
            "<!-- Installed by DevKit-OpenCode v2.0 for Windsurf Cascade. -->\n\n"
        )
        return f"{START_MARKER}\n{note}{body}\n{END_MARKER}\n"
    return f"{START_MARKER}\n{body}\n{END_MARKER}\n"


def merge_markdown_block(existing: str | None, managed_content: str, rules_kind: str) -> str:
    """Insert or update the DEVKIT marker block while preserving all user-written content."""
    if existing is None or not existing.strip():
        return managed_content

    if rules_kind == "cursor_mdc":
        # Dedicated generated Cursor rule file owned by DevKit
        return managed_content

    managed_block_match = _BLOCK_RE.search(managed_content)
    block = managed_block_match.group(0) if managed_block_match else f"{START_MARKER}\n{managed_content.strip()}\n{END_MARKER}"

    if _BLOCK_RE.search(existing):
        updated = _BLOCK_RE.sub(lambda _: block, existing, count=1)
        return updated if updated.endswith("\n") else updated + "\n"

    # If existing file is an exact legacy v1.0 DevKit AGENTS.md, wrap cleanly
    if existing.lstrip().startswith("# AGENTS.md — DevKit OpenCode Engineering Rules"):
        return block + "\n"

    sep = "\n\n" if not existing.endswith("\n\n") else ""
    return existing.rstrip("\n") + sep + block + "\n"


def remove_markdown_block(existing: str) -> str | None:
    """Remove the DEVKIT marker block. Returns None if nothing remains."""
    if not _BLOCK_RE.search(existing):
        return existing
    stripped = _BLOCK_RE.sub("", existing).strip()
    if not stripped:
        return None
    return stripped + "\n"


def merge_opencode_jsonc(
    existing_raw: str | None,
    template_raw: str,
    skill_names: list[str],
) -> tuple[str, bool]:
    """Non-destructively merge DevKit skill permissions & AGENTS.md instruction into opencode.jsonc.

    Returns (new_content, merged_into_existing).
    """
    if existing_raw is None or not existing_raw.strip():
        return template_raw, False

    try:
        cfg = json.loads(strip_jsonc_comments(existing_raw))
    except json.JSONDecodeError:
        # Preserve corrupt/unparseable user file via backup by replacing with valid template
        return template_raw, False

    if not isinstance(cfg, dict):
        return template_raw, False

    instructions = cfg.setdefault("instructions", [])
    if isinstance(instructions, list) and "AGENTS.md" not in instructions:
        instructions.append("AGENTS.md")

    permission = cfg.setdefault("permission", {})
    if isinstance(permission, dict):
        skill_perms = permission.setdefault("skill", {})
        if isinstance(skill_perms, dict):
            for name in skill_names:
                skill_perms.setdefault(name, "allow")

    return json.dumps(cfg, indent=2) + "\n", True
