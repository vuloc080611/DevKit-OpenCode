"""Skill catalog introspection, frontmatter parsing, and relevance-ranked search."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from devkit_cli.profiles import ALL_SKILLS, PROFILES, resolve_source_root


@dataclass(frozen=True)
class SkillMetadata:
    """Parsed metadata and structure for a single DevKit SKILL.md."""

    name: str
    description: str
    path: Path
    profiles: tuple[str, ...]
    headings: tuple[str, ...]
    word_count: int
    body: str

    def to_dict(self, *, include_body: bool = False) -> dict[str, object]:
        data: dict[str, object] = {
            "name": self.name,
            "description": self.description,
            "path": str(self.path),
            "profiles": list(self.profiles),
            "headings": list(self.headings),
            "word_count": self.word_count,
        }
        if include_body:
            data["body"] = self.body
        return data


def _parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse minimal YAML frontmatter delimited by `---` lines without external deps."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_idx: int | None = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text

    meta: dict[str, str] = {}
    current_key: str | None = None
    for raw_line in lines[1:end_idx]:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if ":" in raw_line and not raw_line.startswith((" ", "\t")):
            key, val = raw_line.split(":", 1)
            k = key.strip()
            v = val.strip().strip('"').strip("'")
            if v in {"|", ">", "|-", ">-"}:
                meta[k] = ""
                current_key = k
            else:
                meta[k] = v
                current_key = k
        elif current_key is not None and raw_line.startswith((" ", "\t")):
            existing = meta.get(current_key, "")
            meta[current_key] = f"{existing} {stripped}".strip() if existing else stripped

    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    return meta, body


def _extract_headings(body: str) -> tuple[str, ...]:
    headings: list[str] = []
    for line in body.splitlines():
        m = re.match(r"^#{1,3}\s+(.+?)\s*$", line)
        if m:
            headings.append(m.group(1).strip())
    return tuple(headings)


def _profiles_for_skill(skill_name: str) -> tuple[str, ...]:
    return tuple(
        prof_name
        for prof_name, members in PROFILES.items()
        if skill_name in members
    )


def load_skill_catalog(source_root: Path | None = None) -> list[SkillMetadata]:
    """Load metadata for all canonical skills in `skills/<name>/SKILL.md`."""
    root = resolve_source_root(source_root)
    skills_root = root / "skills"
    catalog: list[SkillMetadata] = []

    for skill_name in ALL_SKILLS:
        skill_file = skills_root / skill_name / "SKILL.md"
        if not skill_file.is_file():
            continue
        raw = skill_file.read_text(encoding="utf-8")
        meta, body = _parse_frontmatter(raw)
        catalog.append(
            SkillMetadata(
                name=meta.get("name") or skill_name,
                description=meta.get("description", ""),
                path=skill_file,
                profiles=_profiles_for_skill(skill_name),
                headings=_extract_headings(body),
                word_count=len(body.split()),
                body=body,
            )
        )
    return catalog


def get_skill_metadata(skill_name: str, source_root: Path | None = None) -> SkillMetadata | None:
    """Look up a single skill by exact name (case-insensitive)."""
    needle = skill_name.strip().lower()
    for item in load_skill_catalog(source_root):
        if item.name.lower() == needle:
            return item
    return None


def search_skills(
    query: str,
    *,
    profile: str | None = None,
    source_root: Path | None = None,
) -> list[SkillMetadata]:
    """Search skills by keyword across name, description, headings, and body (relevance ranked)."""
    tokens = [tok for tok in re.split(r"\s+", query.strip().lower()) if tok]
    if not tokens:
        return []

    allowed: set[str] | None = None
    if profile is not None:
        if profile not in PROFILES:
            raise ValueError(f"Unknown profile `{profile}`. Choose from: {', '.join(PROFILES)}")
        allowed = set(PROFILES[profile])

    scored: list[tuple[int, str, SkillMetadata]] = []
    for item in load_skill_catalog(source_root):
        if allowed is not None and item.name not in allowed:
            continue

        name_l = item.name.lower()
        desc_l = item.description.lower()
        headings_l = " ".join(item.headings).lower()
        body_l = item.body.lower()

        score = 0
        matched_all = True
        for tok in tokens:
            tok_score = 0
            if tok == name_l:
                tok_score += 20
            elif tok in name_l:
                tok_score += 10
            if tok in desc_l:
                tok_score += 6
            if tok in headings_l:
                tok_score += 4
            if tok in body_l:
                tok_score += 1
            if tok_score == 0:
                matched_all = False
                break
            score += tok_score

        if matched_all and score > 0:
            scored.append((score, item.name, item))

    scored.sort(key=lambda row: (-row[0], row[1]))
    return [row[2] for row in scored]
