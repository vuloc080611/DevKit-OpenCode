"""Canonical skill profiles and multi-agent directory layouts."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ALL_SKILLS: tuple[str, ...] = (
    # A. Planning & Requirements
    "grill-me",
    "spec-writer",
    "project-planner",
    "architecture-decision",
    # B. Implementation Discipline
    "tdd-workflow",
    "incremental-implementation",
    "systematic-debugging",
    "verification-before-done",
    # C. Code Quality, Security & Operations
    "code-review",
    "security-review",
    "performance-review",
    "refactor-safe",
    "code-simplification",
    "testing-strategy",
    "incident-postmortem",
    # D. Daily Dev Tools & Automation
    "git-commit",
    "changelog-generator",
    "readme-generator",
    "docs-writer",
    "ci-cd-pipeline",
    # E. Web, Backend & Infrastructure
    "api-designer",
    "database-schema",
    "frontend-component",
    "docker-setup",
    "observability-logging",
    # F. Student & Learning
    "dsa-explainer",
    "leetcode-helper",
    "assignment-helper",
)

PROFILES: dict[str, tuple[str, ...]] = {
    "core": (
        "grill-me",
        "project-planner",
        "tdd-workflow",
        "systematic-debugging",
        "verification-before-done",
        "code-review",
        "security-review",
        "git-commit",
        "readme-generator",
    ),
    "web": (
        "grill-me",
        "spec-writer",
        "project-planner",
        "architecture-decision",
        "tdd-workflow",
        "incremental-implementation",
        "systematic-debugging",
        "verification-before-done",
        "code-review",
        "security-review",
        "performance-review",
        "git-commit",
        "api-designer",
        "database-schema",
        "frontend-component",
        "docker-setup",
        "observability-logging",
        "ci-cd-pipeline",
    ),
    "student": (
        "grill-me",
        "project-planner",
        "systematic-debugging",
        "verification-before-done",
        "code-review",
        "git-commit",
        "readme-generator",
        "dsa-explainer",
        "leetcode-helper",
        "assignment-helper",
    ),
    "backend": (
        "grill-me",
        "spec-writer",
        "architecture-decision",
        "tdd-workflow",
        "incremental-implementation",
        "systematic-debugging",
        "verification-before-done",
        "code-review",
        "security-review",
        "performance-review",
        "testing-strategy",
        "api-designer",
        "database-schema",
        "docker-setup",
        "observability-logging",
        "ci-cd-pipeline",
        "incident-postmortem",
        "git-commit",
    ),
    "devops": (
        "architecture-decision",
        "systematic-debugging",
        "verification-before-done",
        "security-review",
        "performance-review",
        "docker-setup",
        "observability-logging",
        "ci-cd-pipeline",
        "incident-postmortem",
        "git-commit",
        "changelog-generator",
    ),
    "all": ALL_SKILLS,
}

PROFILE_DESCRIPTIONS: dict[str, str] = {
    "core": "Essential daily engineering workflow (9 skills)",
    "web": "Full-stack web & frontend/backend delivery (18 skills)",
    "backend": "API, database, security, performance & SRE discipline (18 skills)",
    "devops": "Containers, CI/CD, observability, security & postmortems (11 skills)",
    "student": "CS coursework, DSA, LeetCode & assignment guidance (10 skills)",
    "all": "Complete DevKit-OpenCode catalog (28 skills)",
}

SUPPORTED_AGENTS: tuple[str, ...] = (
    "opencode",
    "claude",
    "cursor",
    "antigravity",
    "windsurf",
    "codex",
)


@dataclass(frozen=True)
class AgentLayout:
    agent: str
    skills_dir: Path
    commands_dir: Path | None
    rules_file: Path | None
    rules_kind: str  # "agents_md" | "claude_md" | "cursor_mdc" | "windsurfrules" | "none"
    jsonc_config: Path | None
    manifest_file: Path


def resolve_source_root(explicit_root: Path | None = None) -> Path:
    """Locate the repository root or wheel-bundled assets directory."""
    if explicit_root is not None:
        return explicit_root.resolve()

    repo_root = Path(__file__).resolve().parent.parent
    if (repo_root / "skills").is_dir() and (repo_root / "AGENTS.md").is_file():
        return repo_root

    bundled = Path(__file__).resolve().parent / "_bundled"
    if (bundled / "skills").is_dir():
        return bundled

    raise FileNotFoundError(
        "Could not locate DevKit skills/ directory. Run from repository root or reinstall devkit-opencode."
    )


def _xdg_config_home(home: Path) -> Path:
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg and os.name != "nt":
        return Path(xdg)
    return home / ".config"


def resolve_agent_layout(
    agent: str,
    *,
    scope: str = "global",
    project_dir: Path | None = None,
    target_dir: Path | None = None,
    home_dir: Path | None = None,
) -> AgentLayout:
    """Compute exact installation paths for a given AI agent and scope."""
    if agent not in SUPPORTED_AGENTS:
        raise ValueError(f"Unsupported agent `{agent}`. Choose from: {', '.join(SUPPORTED_AGENTS)}")

    home = (home_dir or Path.home()).resolve()
    proj = (project_dir or Path.cwd()).resolve()

    if target_dir is not None:
        base = target_dir.resolve()
        if agent == "opencode":
            return AgentLayout(
                agent=agent,
                skills_dir=base / "skills",
                commands_dir=base / "commands",
                rules_file=base / "AGENTS.md",
                rules_kind="agents_md",
                jsonc_config=base / "opencode.jsonc",
                manifest_file=base / ".devkit-manifest.json",
            )
        agent_base = base / agent
        if agent == "claude":
            return AgentLayout(
                agent=agent,
                skills_dir=agent_base / "skills",
                commands_dir=agent_base / "commands",
                rules_file=agent_base / "CLAUDE.md",
                rules_kind="claude_md",
                jsonc_config=None,
                manifest_file=agent_base / ".devkit-manifest.json",
            )
        if agent == "cursor":
            return AgentLayout(
                agent=agent,
                skills_dir=agent_base / "skills",
                commands_dir=None,
                rules_file=agent_base / "rules" / "devkit.mdc",
                rules_kind="cursor_mdc",
                jsonc_config=None,
                manifest_file=agent_base / ".devkit-manifest.json",
            )
        if agent == "windsurf":
            return AgentLayout(
                agent=agent,
                skills_dir=agent_base / "skills",
                commands_dir=None,
                rules_file=agent_base / ".windsurfrules",
                rules_kind="windsurfrules",
                jsonc_config=None,
                manifest_file=agent_base / ".devkit-manifest.json",
            )
        return AgentLayout(
            agent=agent,
            skills_dir=agent_base / "skills",
            commands_dir=None,
            rules_file=agent_base / "AGENTS.md",
            rules_kind="agents_md",
            jsonc_config=None,
            manifest_file=agent_base / ".devkit-manifest.json",
        )

    if scope == "project":
        if agent == "opencode":
            return AgentLayout(
                agent=agent,
                skills_dir=proj / ".opencode" / "skills",
                commands_dir=proj / ".opencode" / "commands",
                rules_file=proj / "AGENTS.md",
                rules_kind="agents_md",
                jsonc_config=proj / "opencode.jsonc",
                manifest_file=proj / ".opencode" / ".devkit-manifest.json",
            )
        if agent == "claude":
            return AgentLayout(
                agent=agent,
                skills_dir=proj / ".claude" / "skills",
                commands_dir=proj / ".claude" / "commands",
                rules_file=proj / "CLAUDE.md",
                rules_kind="claude_md",
                jsonc_config=None,
                manifest_file=proj / ".claude" / ".devkit-manifest.json",
            )
        if agent == "cursor":
            return AgentLayout(
                agent=agent,
                skills_dir=proj / ".cursor" / "skills",
                commands_dir=None,
                rules_file=proj / ".cursor" / "rules" / "devkit.mdc",
                rules_kind="cursor_mdc",
                jsonc_config=None,
                manifest_file=proj / ".cursor" / ".devkit-manifest.json",
            )
        if agent == "antigravity":
            return AgentLayout(
                agent=agent,
                skills_dir=proj / ".agents" / "skills",
                commands_dir=None,
                rules_file=proj / "AGENTS.md",
                rules_kind="agents_md",
                jsonc_config=None,
                manifest_file=proj / ".agents" / ".devkit-manifest-antigravity.json",
            )
        if agent == "windsurf":
            return AgentLayout(
                agent=agent,
                skills_dir=proj / ".windsurf" / "skills",
                commands_dir=None,
                rules_file=proj / ".windsurfrules",
                rules_kind="windsurfrules",
                jsonc_config=None,
                manifest_file=proj / ".windsurf" / ".devkit-manifest.json",
            )
        # codex
        return AgentLayout(
            agent=agent,
            skills_dir=proj / ".agents" / "skills",
            commands_dir=None,
            rules_file=proj / "AGENTS.md",
            rules_kind="agents_md",
            jsonc_config=None,
            manifest_file=proj / ".agents" / ".devkit-manifest-codex.json",
        )

    # scope == "global"
    if agent == "opencode":
        base = _xdg_config_home(home) / "opencode"
        return AgentLayout(
            agent=agent,
            skills_dir=base / "skills",
            commands_dir=base / "commands",
            rules_file=base / "AGENTS.md",
            rules_kind="agents_md",
            jsonc_config=base / "opencode.jsonc",
            manifest_file=base / ".devkit-manifest.json",
        )
    if agent == "claude":
        base = home / ".claude"
        return AgentLayout(
            agent=agent,
            skills_dir=base / "skills",
            commands_dir=base / "commands",
            rules_file=base / "CLAUDE.md",
            rules_kind="claude_md",
            jsonc_config=None,
            manifest_file=base / ".devkit-manifest.json",
        )
    if agent == "cursor":
        base = home / ".cursor"
        return AgentLayout(
            agent=agent,
            skills_dir=base / "skills",
            commands_dir=None,
            rules_file=base / "rules" / "devkit.mdc",
            rules_kind="cursor_mdc",
            jsonc_config=None,
            manifest_file=base / ".devkit-manifest.json",
        )
    if agent == "antigravity":
        base = home / ".gemini" / "config"
        return AgentLayout(
            agent=agent,
            skills_dir=base / "skills",
            commands_dir=None,
            rules_file=base / "AGENTS.md",
            rules_kind="agents_md",
            jsonc_config=None,
            manifest_file=base / ".devkit-manifest.json",
        )
    if agent == "windsurf":
        base = home / ".codeium" / "windsurf"
        return AgentLayout(
            agent=agent,
            skills_dir=base / "skills",
            commands_dir=None,
            rules_file=base / "global_rules.md",
            rules_kind="windsurfrules",
            jsonc_config=None,
            manifest_file=base / ".devkit-manifest.json",
        )
    # codex
    base = home / ".agents"
    return AgentLayout(
        agent=agent,
        skills_dir=base / "skills",
        commands_dir=None,
        rules_file=base / "AGENTS.md",
        rules_kind="agents_md",
        jsonc_config=None,
        manifest_file=base / ".devkit-manifest.json",
    )
