import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from devkit_cli.cli import main as cli_main  # noqa: E402
from devkit_cli.installer import (  # noqa: E402
    check_status_and_doctor,
    expand_agents,
    install_for_agent,
    uninstall_for_agent,
)
from devkit_cli.merger import (  # noqa: E402
    END_MARKER,
    START_MARKER,
    merge_markdown_block,
    merge_opencode_jsonc,
    remove_markdown_block,
)
from devkit_cli.profiles import ALL_SKILLS, PROFILES, SUPPORTED_AGENTS  # noqa: E402


class InstallerAndMergerTests(unittest.TestCase):
    def test_profiles_are_consistent(self) -> None:
        self.assertEqual(len(ALL_SKILLS), 28)
        self.assertEqual(len(PROFILES["core"]), 9)
        self.assertEqual(len(PROFILES["all"]), 28)
        self.assertEqual(expand_agents("all"), list(SUPPORTED_AGENTS))

    def test_dry_run_creates_zero_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "out"
            report = install_for_agent(
                "opencode",
                target_dir=target,
                profile="core",
                dry_run=True,
                source_root=ROOT,
            )
            self.assertEqual(len(report.installed_skills), 9)
            self.assertEqual(len(report.installed_commands), 10)
            self.assertFalse(target.exists())

    def test_install_all_agents_and_doctor_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "multi"
            for agent in SUPPORTED_AGENTS:
                report = install_for_agent(
                    agent,
                    target_dir=target,
                    profile="core",
                    source_root=ROOT,
                )
                self.assertEqual(len(report.installed_skills), 9)
                self.assertTrue((report.skills_dir / "grill-me" / "SKILL.md").is_file())

            # Cursor generates .mdc with YAML frontmatter
            cursor_mdc = target / "cursor" / "rules" / "devkit.mdc"
            self.assertTrue(cursor_mdc.is_file())
            self.assertIn("alwaysApply: true", cursor_mdc.read_text(encoding="utf-8"))

            # Claude generates CLAUDE.md + commands
            self.assertTrue((target / "claude" / "CLAUDE.md").is_file())
            self.assertEqual(len(list((target / "claude" / "commands").glob("*.md"))), 10)

            # Doctor passes with 0 issues
            lines, issues = check_status_and_doctor(
                list(SUPPORTED_AGENTS), target_dir=target, run_doctor=True
            )
            self.assertEqual(issues, 0, "\n".join(lines))

    def test_non_destructive_rules_and_jsonc_merge_and_surgical_uninstall(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "oc"
            target.mkdir(parents=True)

            # Pre-existing user files + custom user skill
            user_agents = target / "AGENTS.md"
            user_agents.write_text("# My Personal Rules\nAlways use tabs.\n", encoding="utf-8")

            user_jsonc = target / "opencode.jsonc"
            user_jsonc.write_text(
                '{\n  // custom user model\n  "model": "openai/gpt-5",\n  "permission": { "skill": { "my-custom": "allow" } }\n}\n',
                encoding="utf-8",
            )

            custom_skill = target / "skills" / "my-custom-skill"
            custom_skill.mkdir(parents=True)
            (custom_skill / "SKILL.md").write_text("# My Custom Skill\n", encoding="utf-8")

            report = install_for_agent(
                "opencode",
                target_dir=target,
                profile="student",
                source_root=ROOT,
            )
            self.assertEqual(len(report.installed_skills), len(PROFILES["student"]))
            self.assertEqual(len(report.backups), 2)

            # Existing user rules preserved alongside DEVKIT marker block
            merged_agents = user_agents.read_text(encoding="utf-8")
            self.assertIn("# My Personal Rules", merged_agents)
            self.assertIn(START_MARKER, merged_agents)
            self.assertIn(END_MARKER, merged_agents)

            # Existing user model and custom skill permission preserved in JSONC
            merged_cfg = json.loads(user_jsonc.read_text(encoding="utf-8"))
            self.assertEqual(merged_cfg["model"], "openai/gpt-5")
            self.assertEqual(merged_cfg["permission"]["skill"]["my-custom"], "allow")
            self.assertEqual(merged_cfg["permission"]["skill"]["dsa-explainer"], "allow")
            self.assertIn("AGENTS.md", merged_cfg["instructions"])

            # Surgical uninstall removes DevKit skills/block while preserving user content & custom skill
            uninstall_for_agent("opencode", target_dir=target)
            self.assertTrue((custom_skill / "SKILL.md").is_file())
            self.assertFalse((target / "skills" / "dsa-explainer").exists())
            self.assertFalse((target / ".devkit-manifest.json").exists())

            post_agents = user_agents.read_text(encoding="utf-8")
            self.assertIn("# My Personal Rules", post_agents)
            self.assertNotIn(START_MARKER, post_agents)

    def test_symlink_mode_installs_and_uninstalls_without_deleting_source(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "sym"
            report = install_for_agent(
                "opencode",
                target_dir=target,
                profile="core",
                symlink=True,
                skip_config=True,
                include_commands=False,
                source_root=ROOT,
            )
            self.assertEqual(len(report.installed_skills), 9)
            self.assertTrue((target / "skills" / "tdd-workflow" / "SKILL.md").is_file())

            uninstall_for_agent("opencode", target_dir=target)
            self.assertFalse((target / "skills" / "tdd-workflow").exists())
            # Source repo skill MUST remain completely untouched!
            self.assertTrue((ROOT / "skills" / "tdd-workflow" / "SKILL.md").is_file())

    def test_markdown_and_jsonc_merge_helpers_directly(self) -> None:
        merged = merge_markdown_block("User note", f"{START_MARKER}\nDevKit v1\n{END_MARKER}\n", "agents_md")
        updated = merge_markdown_block(merged, f"{START_MARKER}\nDevKit v2\n{END_MARKER}\n", "agents_md")
        self.assertIn("User note", updated)
        self.assertIn("DevKit v2", updated)
        self.assertNotIn("DevKit v1", updated)
        self.assertEqual(remove_markdown_block(updated), "User note\n")

        out_cfg, was_merged = merge_opencode_jsonc('{"model": "x"}', "{}", ["grill-me"])
        self.assertTrue(was_merged)
        parsed = json.loads(out_cfg)
        self.assertEqual(parsed["model"], "x")
        self.assertEqual(parsed["permission"]["skill"]["grill-me"], "allow")

    def test_cli_list_and_invalid_agent_exit_codes(self) -> None:
        self.assertEqual(cli_main(["list", "--profile", "web"]), 0)
        self.assertEqual(cli_main(["install", "--agent", "unknown-agent"]), 2)


if __name__ == "__main__":
    unittest.main()
