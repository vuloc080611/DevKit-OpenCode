import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT))
import validate  # noqa: E402


class ValidateScriptTests(unittest.TestCase):
    def test_strip_jsonc_preserves_urls_inside_strings(self) -> None:
        raw = """{
  // top comment
  "$schema": "https://opencode.ai/config.json",
  "note": "keep /* not a comment */ and // slashes" /* trailing */
}"""
        parsed = json.loads(validate.strip_jsonc_comments(raw))
        self.assertEqual(parsed["$schema"], "https://opencode.ai/config.json")
        self.assertEqual(parsed["note"], "keep /* not a comment */ and // slashes")

    def test_parse_yaml_frontmatter_handles_multiline_folded_and_nested_metadata(self) -> None:
        fm = """name: sample-skill
description: >-
  Line one of description
  continues cleanly on line two.
compatibility: opencode, claude-code
metadata:
  category: quality
  version: "2.0.0"
"""
        parsed = validate.parse_yaml_frontmatter(fm)
        self.assertEqual(parsed["name"], "sample-skill")
        self.assertEqual(
            parsed["description"],
            "Line one of description continues cleanly on line two.",
        )
        self.assertEqual(parsed["metadata"]["version"], "2.0.0")

    def test_parse_yaml_frontmatter_rejects_malformed_lines(self) -> None:
        with self.assertRaises(ValueError):
            validate.parse_yaml_frontmatter("name sample-without-colon\n")

    def test_check_markdown_links_ignores_code_fences_and_flags_broken(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "real.md").write_text("# Real\n", encoding="utf-8")
            doc = root / "doc.md"
            doc.write_text(
                "[ok](real.md)\n`[ignored-inline](missing-inline.md)`\n```md\n[ignored](missing-inside-fence.md)\n```\n[bad](missing.md)\n",
                encoding="utf-8",
            )
            errors: list[str] = []
            validate.check_markdown_links(doc, errors, root=root)
            self.assertEqual(len(errors), 1)
            self.assertIn("missing.md", errors[0])

    def test_validate_skills_requires_grounded_in_and_references(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sdir = root / "skills" / "demo-skill"
            sdir.mkdir(parents=True)
            (sdir / "SKILL.md").write_text(
                "---\n"
                "name: demo-skill\n"
                "description: Demo skill for test.\n"
                "compatibility: opencode\n"
                "---\n\n"
                "## Step-by-Step Workflow\n1. Do X.\n\n"
                "## Anti-Patterns\n- None.\n\n"
                "## Examples\n- Example.\n",
                encoding="utf-8",
            )
            errors: list[str] = []
            validate.validate_skills(errors, root=root)
            joined = "\n".join(errors)
            self.assertIn("Grounded In", joined)
            self.assertIn("references/", joined)

    def test_validate_commands_requires_valid_skill_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            cmd_dir = Path(tmp)
            (cmd_dir / "orphan.md").write_text(
                "---\ndescription: Broken command\nagent: plan\n---\n\nUse `nonexistent-skill`.\n",
                encoding="utf-8",
            )
            errors: list[str] = []
            validate.validate_commands(["grill-me"], errors, commands_dir=cmd_dir)
            self.assertEqual(len(errors), 1)
            self.assertIn("must reference at least one valid skill", errors[0])

    def test_repo_passes_full_validation(self) -> None:
        self.assertEqual(validate.main(), 0)


if __name__ == "__main__":
    unittest.main()
