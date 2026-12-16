# SemVer v2.0.0 & Keep a Changelog v1.1.0 Release Guide

Reference guide for `changelog-generator`, grounded in **Keep a Changelog v1.1.0** and **Semantic Versioning (SemVer) v2.0.0**.

## 1. Version Bump Decision Matrix (SemVer v2.0.0)

| Release Type | Bump | Trigger Criteria |
|---|---|---|
| **MAJOR (`X.0.0`)** | `1.4.2 → 2.0.0` | Any incompatible public API, CLI flag, config schema, or minimum runtime drop (`BREAKING CHANGE:` / `<type>!:`). |
| **MINOR (`0.Y.0`)** | `1.4.2 → 1.5.0` | Backward-compatible new features (`feat`), new optional flags/APIs, or new deprecations. |
| **PATCH (`0.0.Z`)** | `1.4.2 → 1.4.3` | Backward-compatible bug fixes (`fix`), security patches, or measurable internal perf fixes (`perf`). |
| **Pre-1.0 (`0.y.z`)** | `0.5.0 → 0.6.0` | Minor bump may introduce breaking changes before initial stable `1.0.0`; still call out Migration steps clearly! |

## 2. Keep a Changelog v1.1.0 Guiding Principles

- **Changelogs are for humans, not git dump bots:** Rewrite raw commit subjects into user-visible outcomes.
- **Group strictly into canonical sections:** `Breaking Changes` (top when present), `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`.
- **Use ISO-8601 dates (`YYYY-MM-DD`)** and maintain bottom comparison links (`[2.0.0]: https://.../compare/v1.0.0...v2.0.0`).
- **Migration Guide rule:** Every Breaking Change or Deprecated item must state **Before → After** or the exact command/config update required.
