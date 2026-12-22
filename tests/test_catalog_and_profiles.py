"""Unit tests for DevKit-OpenCode catalog search, show inspection, and profiles."""

from __future__ import annotations

import json

import pytest

from devkit_cli.catalog import get_skill_metadata, load_skill_catalog, search_skills
from devkit_cli.cli import main
from devkit_cli.profiles import ALL_SKILLS, PROFILE_DESCRIPTIONS, PROFILES


def test_every_canonical_skill_loads_with_description() -> None:
    catalog = load_skill_catalog()
    names = [item.name for item in catalog]
    assert len(catalog) == len(ALL_SKILLS)
    assert set(names) == set(ALL_SKILLS)
    for item in catalog:
        assert item.description.strip(), f"Missing description for {item.name}"
        assert item.word_count > 50, f"Unexpectedly short SKILL.md for {item.name}"


def test_backend_and_devops_profiles_reference_valid_skills() -> None:
    assert "backend" in PROFILES
    assert "devops" in PROFILES
    all_set = set(ALL_SKILLS)
    for name, members in PROFILES.items():
        assert name in PROFILE_DESCRIPTIONS
        assert len(members) == len(set(members)), f"Duplicate skill in profile {name}"
        assert set(members).issubset(all_set), f"Unknown skill in profile {name}"


def test_search_skills_ranking_and_profile_filter() -> None:
    owasp_hits = search_skills("owasp")
    assert owasp_hits
    assert owasp_hits[0].name == "security-review"

    tdd_hits = search_skills("tdd")
    assert tdd_hits
    assert tdd_hits[0].name == "tdd-workflow"

    devops_hits = search_skills("docker", profile="devops")
    assert any(h.name == "docker-setup" for h in devops_hits)
    assert all(h.name in PROFILES["devops"] for h in devops_hits)

    assert search_skills("definitely-nonexistent-xyz-token") == []


def test_cli_list_search_show_and_profiles_json(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["profiles", "--json"]) == 0
    prof_data = json.loads(capsys.readouterr().out)
    assert prof_data["count"] == len(PROFILES)
    assert any(p["name"] == "backend" for p in prof_data["profiles"])

    assert main(["list", "--profile", "devops", "--json"]) == 0
    list_data = json.loads(capsys.readouterr().out)
    assert list_data["profile"] == "devops"
    assert list_data["count"] == len(PROFILES["devops"])

    assert main(["search", "security", "--json"]) == 0
    search_data = json.loads(capsys.readouterr().out)
    assert search_data["count"] >= 1
    assert search_data["results"][0]["name"] == "security-review"

    assert main(["show", "tdd-workflow", "--json"]) == 0
    show_data = json.loads(capsys.readouterr().out)
    assert show_data["name"] == "tdd-workflow"
    assert "core" in show_data["profiles"]
    assert "body" not in show_data

    assert main(["show", "tdd-workflow", "--raw", "--json"]) == 0
    raw_data = json.loads(capsys.readouterr().out)
    assert "body" in raw_data and len(raw_data["body"]) > 100

    assert main(["show", "nonexistent-skill"]) == 1
    err = capsys.readouterr().err
    assert "unknown skill" in err.lower()


def test_get_skill_metadata_case_insensitive() -> None:
    meta = get_skill_metadata("API-DESIGNER")
    assert meta is not None
    assert meta.name == "api-designer"
    assert "backend" in meta.profiles
