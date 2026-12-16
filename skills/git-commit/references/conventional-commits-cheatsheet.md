# Conventional Commits v1.0.0 & Atomic Git Hygiene Cheat Sheet

Reference guide for `git-commit`, grounded in **Conventional Commits v1.0.0**, **Chris Beams (*How to Write a Git Commit Message*)**, and **Linux Kernel / Git Project commit guidelines**.

## 1. Conventional Commit Type Matrix (v1.0.0)

| Type | SemVer Impact | Use When |
|---|---|---|
| `feat` | `MINOR` | Adds a new user-facing capability or API endpoint |
| `fix` | `PATCH` | Fixes a defect in production code |
| `perf` | `PATCH` | Measurable performance improvement without behavior change |
| `refactor` | None | Structural code cleanup with zero external behavior change |
| `test` | None | Adds or updates tests only |
| `docs` | None | Documentation or docstring changes only |
| `build` / `ci` | None | Build tooling, dependencies, or CI workflow configs |
| `chore` | None | Maintenance tasks (gitignore, release metadata) |
| `<type>!` or `BREAKING CHANGE:` | `MAJOR` | Incompatible API/CLI/schema change requiring user migration |

## 2. Chris Beams' Seven Rules for Readable Commits

1. Separate subject from body with a blank line.
2. Limit the subject line to **50–72 characters**.
3. Do not end the subject line with a period.
4. Use the **imperative mood** in the subject line (*"If applied, this commit will `<your subject>`"* — e.g., `fix(auth): reject expired refresh tokens`, NOT `"fixed"` or `"fixing"`).
5. Wrap the body at 72 characters.
6. Use the body to explain **what and why** vs. *how* (the diff already shows *how*).
7. Use standard Git trailers at the bottom (`Fixes #123`, `Refs: #45`, `BREAKING CHANGE: ...`).

## 3. Pre-Commit Secret & Atomicity Gate

- **Never commit:** `.env*`, private keys (`BEGIN ... PRIVATE KEY`), API tokens (`ghp_`, `sk-`, `AKIA`, `pypi-`), temporary debug prints, or unrelated formatting churn.
- **One concern per commit:** If `git diff` mixes a bugfix, a refactor, and a docs tweak, split with `git add <file>` or `git add -p` so `git bisect` and `git revert` remain surgical.
