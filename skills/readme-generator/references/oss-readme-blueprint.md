# Open-Source README Blueprint (Standard Readme & Diátaxis)

Reference guide for `readme-generator`, grounded in **Standard Readme Spec**, **GitHub Open Source Guides**, and **Diátaxis** (keeping `README.md` focused on rapid onboarding rather than dumping an encyclopedia).

## 1. Two-Minute Onboarding Rule

A first-time developer opening `README.md` must answer 4 questions within 120 seconds:
1. **What is this and why should I care?** (1–2 sentence value proposition + concrete differentiator).
2. **Can I install and run it right now?** (Verified 1–3 copy-pasteable commands).
3. **What does real output look like?** (Compact code block, CLI snippet, or screenshot/table).
4. **Where do I go next?** (Links to `INSTALL.md`, `docs/`, `CONTRIBUTING.md`, `CHANGELOG.md`, `LICENSE`).

## 2. Section Blueprint by Project Archetype

| Archetype | Essential Sections | Keep Out of README (Link to `docs/` instead) |
|---|---|---|
| **CLI Tool** | Install (`pipx`/`brew`/`npx`), Quickstart example, Command/Flags table, Safety/Exit codes | Exhaustive internal architecture or 50-flag manual |
| **Library / SDK** | Install, 10-line Minimal Working Example, Core API summary, Compatibility matrix | Auto-generated class dump |
| **Web App / Backend API** | Prerequisites, `.env.example` table, Local/Docker startup, Key Endpoints, Test command | Full OpenAPI spec (link to `docs/api.md` or `/docs`) |
| **Skill / Config Kit** | Supported tools/agents, 1-command install, Catalog table, Verification check | Raw full prompt contents |

## 3. Ground-Truth Verification Checklist

Before saving `README.md`, verify every claim against real files:
- Every command/script exists verbatim in `package.json`, `pyproject.toml`, `Makefile`, or `scripts/`.
- Every environment variable name appears in `.env.example` or config parser code.
- Every relative link resolves cleanly (`[text](path)` — zero 404s).
