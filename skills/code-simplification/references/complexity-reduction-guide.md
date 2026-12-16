# Complexity Reduction & Abstraction Guide (Ousterhout & Sandi Metz)

Reference guide for `code-simplification`, grounded in **John Ousterhout (*A Philosophy of Software Design*, 2nd ed.)**, **Sandi Metz (*The Wrong Abstraction*)**, and **SonarSource Cognitive Complexity (G. Ann Campbell)**.

## 1. Three Symptoms of Software Complexity (John Ousterhout)

Target edits that directly reduce at least one of Ousterhout's three complexity symptoms:
1. **Change Amplification:** A tiny requirement change forces edits across 6 files (fix by consolidating duplicated knowledge or removing pass-through layers).
2. **Cognitive Load:** A reader must hold 5 flags, 4 nesting levels, and 3 indirection jumps in their head to trace one branch (fix with guard clauses, shallow control flow, and descriptive domain names).
3. **Unknown Unknowns:** Hidden global side effects or implicit contracts make it unclear which files must be updated (fix by making dependencies and invariants explicit).

## 2. Deep Modules vs Shallow Modules (Ousterhout)

- **Deep Module (Good):** Simple, small interface hiding substantial, tricky implementation details (e.g., `verifyWebhookSignature(rawBody, header, secret)`).
- **Shallow Module (Remove/Inline):** Interface is almost as complex as its implementation (e.g., a 1-method `UserServiceFactory` wrapping a single `UserService` class, or 3 layers of pass-through DTO mappers that add zero translation).

## 3. Duplication vs The Wrong Abstraction (Sandi Metz)

> *"Duplication is far cheaper than the wrong abstraction."*

Before merging two similar code blocks, check:
- Do both represent the **exact same business rule** that will evolve together? → **Merge into one clean helper.**
- Do they only look similar *coincidentally* (e.g., Order Tax vs Affiliate Commission) and already need boolean flags (`isAffiliate`, `skipRounding`) to fit together? → **Keep separate or inline back** instead of creating a parameterized monster.

## 4. Cognitive Complexity Rules (SonarSource / G. Ann Campbell)

Unlike raw line count, **Cognitive Complexity** penalizes what actually exhausts human readers:
- **+1 per break in linear flow** (`if`, `else if`, `for`, `while`, `catch`, recursion, mixed boolean operators `a && b || c`).
- **+N extra penalty for nesting depth** (an `if` nested 3 levels deep costs 4x more mental effort than a flat guard clause!).
- **Early returns & lookup tables cost ZERO nesting penalty** — prefer them over deep `if/else` pyramids.
