"""Unit tests for DevKit-OpenCode catalog search, show inspection, and profiles."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout

from devkit_cli.catalog import get_skill_metadata, load_skill_catalog, search_skills
from devkit_cli.cli import main
from devkit_cli.profiles import ALL_SKILLS, PROFILE_DESCRIPTIONS, PROFILES


class CatalogAndProfilesTests(unittest.TestCase):
    def test_every_canonical_skill_loads_with_description(self) -> None:
        catalog = load_skill_catalog()
        names = [item.name for item in catalog]
        self.assertEqual(len(catalog), len(ALL_SKILLS))
        self.assertEqual(set(names), set(ALL_SKILLS))
        for item in catalog:
            self.assertTrue(item.description.strip(), f"Missing description for {item.name}")
            self.assertGreater(item.word_count, 50, f"Unexpectedly short SKILL.md for {item.name}")

    def test_backend_and_devops_profiles_reference_valid_skills(self) -> None:
        self.assertIn("backend", PROFILES)
        self.assertIn("devops", PROFILES)
        all_set = set(ALL_SKILLS)
        for name, members in PROFILES.items():
            self.assertIn(name, PROFILE_DESCRIPTIONS)
            self.assertEqual(len(members), len(set(members)), f"Duplicate skill in profile {name}")
            self.assertTrue(set(members).issubset(all_set), f"Unknown skill in profile {name}")

    def test_search_skills_ranking_and_profile_filter(self) -> None:
        owasp_hits = search_skills("owasp")
        self.assertTrue(owasp_hits)
        self.assertEqual(owasp_hits[0].name, "security-review")

        tdd_hits = search_skills("tdd")
        self.assertTrue(tdd_hits)
        self.assertEqual(tdd_hits[0].name, "tdd-workflow")

        devops_hits = search_skills("docker", profile="devops")
        self.assertTrue(any(h.name == "docker-setup" for h in devops_hits))
        self.assertTrue(all(h.name in PROFILES["devops"] for h in devops_hits))

        self.assertEqual(search_skills("definitely-nonexistent-xyz-token"), [])

    def test_cli_list_search_show_and_profiles_json(self) -> None:
        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["profiles", "--json"])
        self.assertEqual(rc, 0)
        prof_data = json.loads(out.getvalue())
        self.assertEqual(prof_data["count"], len(PROFILES))
        self.assertTrue(any(p["name"] == "backend" for p in prof_data["profiles"]))

        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["list", "--profile", "devops", "--json"])
        self.assertEqual(rc, 0)
        list_data = json.loads(out.getvalue())
        self.assertEqual(list_data["profile"], "devops")
        self.assertEqual(list_data["count"], len(PROFILES["devops"]))

        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["search", "security", "--json"])
        self.assertEqual(rc, 0)
        search_data = json.loads(out.getvalue())
        self.assertGreaterEqual(search_data["count"], 1)
        self.assertEqual(search_data["results"][0]["name"], "security-review")

        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["show", "tdd-workflow", "--json"])
        self.assertEqual(rc, 0)
        show_data = json.loads(out.getvalue())
        self.assertEqual(show_data["name"], "tdd-workflow")
        self.assertIn("core", show_data["profiles"])
        self.assertNotIn("body", show_data)

        out = io.StringIO()
        with redirect_stdout(out):
            rc = main(["show", "tdd-workflow", "--raw", "--json"])
        self.assertEqual(rc, 0)
        raw_data = json.loads(out.getvalue())
        self.assertIn("body", raw_data)
        self.assertGreater(len(raw_data["body"]), 100)

        err = io.StringIO()
        with redirect_stderr(err):
            rc = main(["show", "nonexistent-skill"])
        self.assertEqual(rc, 1)
        self.assertIn("unknown skill", err.getvalue().lower())

    def test_get_skill_metadata_case_insensitive(self) -> None:
        meta = get_skill_metadata("API-DESIGNER")
        self.assertIsNotNone(meta)
        assert meta is not None
        self.assertEqual(meta.name, "api-designer")
        self.assertIn("backend", meta.profiles)


if __name__ == "__main__":
    unittest.main()
