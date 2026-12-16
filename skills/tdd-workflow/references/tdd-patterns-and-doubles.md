# TDD Patterns, Test Doubles & Boundary Design

Reference playbook for `tdd-workflow`, grounded in **Kent Beck (*TDD: By Example*)**, **Gerard Meszaros (*xUnit Test Patterns*)**, **Vladimir Khorikov (*Unit Testing: Principles, Practices, and Patterns*)**, and **Nagappan et al. (Microsoft/IBM empirical TDD study)**.

## 1. Four Pillars of a High-Value Unit Test (Vladimir Khorikov)

Evaluate every test you write against all four pillars:
1. **Protection Against Regressions:** Exercises real business logic and non-trivial branches (not trivial getters/setters).
2. **Resistance to Refactoring:** Asserts **observable behavior and outputs**, NOT private method calls or internal implementation steps. (High mock coupling destroys refactoring resistance!)
3. **Fast Feedback:** Runs in milliseconds with zero network/sleep waits so developers actually run it continuously.
4. **Maintainability:** Clear Arrange–Act–Assert (AAA) structure, descriptive test name stating scenario + expected behavior, minimal fixture noise.

## 2. Test Doubles Taxonomy (Gerard Meszaros, *xUnit Test Patterns*)

Choose the lightest test double that preserves real behavior:

| Double Type | Definition | Prefer When |
|---|---|---|
| **Real Object / Pure Function** | Actual production implementation | **Default first choice** for domain logic, parsers, validators, formatters. |
| **Fake** | Working lightweight implementation (e.g., in-memory repository, SQLite `:memory:`) | Testing workflows across stateful boundaries without slow external services. |
| **Stub** | Returns canned answers for controlled inputs (queries / reads) | Controlling clock/time, config, or read-only external API responses. |
| **Spy** | Records calls/arguments made to an external boundary | Verifying outbound side effects (email sent, webhook dispatched). |
| **Mock** | Strict interaction expectation pre-programmed before Act | **Use sparingly — only at unmanaged external boundaries** (payment gateway, SMTP). Never mock internal classes under test. |

## 3. Three Green-Phase Strategies (Kent Beck)

1. **Fake It ('Til You Make It):** Return a constant first, then triangulate with a second test case to generalize.
2. **Triangulation:** Add 2+ concrete test cases with distinct inputs when the right abstraction is not yet obvious.
3. **Obvious Implementation:** When the minimal logic is crystal clear, write it directly and verify green.

## 4. Systematic Edge-Case Checklist (Equivalence Partitioning & Boundary Value Analysis)

After the happy path turns green, pick the next RED test systematically:
- **Numeric boundaries:** `0`, `-1`, `1`, `MAX_SAFE_INTEGER`, `NaN`, `Infinity`, rounding halves.
- **Collections & strings:** empty `[]`/`""`, whitespace-only, single item, duplicate items, Unicode/RTL, max length + 1.
- **State & concurrency:** invalid state transitions, duplicate/idempotent retry, partial failure rollback, expired TTL.
