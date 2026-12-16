# Safe Refactoring Playbook (Fowler 2nd Ed. & Feathers Legacy Code)

Reference guide for `refactor-safe`, grounded in **Martin Fowler (*Refactoring: Improving the Design of Existing Code*, 2nd ed.)**, **Michael Feathers (*Working Effectively with Legacy Code*)**, and **GitClear (2025–2026)**.

## 1. Breaking Dependencies Safely in Untested Legacy Code (Michael Feathers)

When legacy code is too coupled to test directly, apply the **Legacy Code Change Algorithm**:
1. Identify change points and test points.
2. **Break dependencies via Seams** (places where behavior can be altered without editing production logic):
   - *Object Seam:* Pass a clock, HTTP client, or repository via parameter/constructor injection (defaulting to the real implementation for backward compatibility).
   - *Sprout Function / Sprout Class:* Write new logic in a cleanly tested standalone function/module and call it from the legacy function.
   - *Wrap Function:* Rename legacy `pay()` → `legacyPay()`, create a thin wrapper `pay()` that adds new behavior cleanly around it.
3. **Write Characterization Tests:** Lock down *actual* current outputs (including quirky edge behavior) before moving a single line.
4. Make mechanical refactorings one step at a time, running tests after every step.

## 2. Code Smell → Mechanical Move Catalog (Martin Fowler, 2nd Ed.)

| Code Smell | Safe Mechanical Refactoring Move |
|---|---|
| **Long Function** | *Extract Function* (isolate cohesive blocks with clear inputs/outputs) |
| **Long Parameter List** | *Introduce Parameter Object* (typed options struct / DTO) |
| **Divergent Change / God Module** | *Split Phase* (separate parsing/validation → domain calc → persistence) or *Extract Module* |
| **Repeated Switches / Conditionals** | *Replace Conditional with Polymorphism* or *Lookup Table* |
| **Primitive Obsession** | *Replace Primitive with Value Object* (e.g., `MoneyMinor`, `EmailAddress`) |
| **Duplicated Code (GitClear 2026)** | *Slide Statements* + *Extract Function* only after verifying both call sites share the same domain concept |

## 3. Two-Hat Rule (Kent Beck / Martin Fowler)

Never wear the **Refactoring Hat** and the **New Feature / Bug-Fix Hat** in the same commit:
- Refactor commit: tests stay 100% green, external behavior unchanged.
- Feature/fix commit: built cleanly on top of the refactored structure.
