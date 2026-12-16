# Pólya's Heuristic & 4-Tier Progressive Scaffolding Guide

Reference guide for `leetcode-helper`, grounded in **George Pólya (*How to Solve It*)**, **Vygotsky's Zone of Proximal Development (ZPD)**, **Bloom's Taxonomy**, and **CLRS**.

## 1. George Pólya's 4-Step Problem-Solving Heuristic

Guide learners through these four phases rather than handing out memorized tricks:
1. **Understand the Problem:** Restate inputs, outputs, invariants, constraints ($N$, value range, negative numbers, mod $10^9+7$), and draw 1 tiny hand-worked example.
2. **Devise a Plan:** Start from brute force → isolate the redundant work → pick a data structure or state transition eliminating that bottleneck.
3. **Carry Out the Plan:** Verify boundary cases (`0`, `1`, duplicates, overflow, disconnected graphs) before coding.
4. **Look Back (Reflect):** Verify Time/Space Big-O, compare alternative solutions, and name the general pattern so the learner recognizes it on unseen problems.

## 2. Four-Tier Anti-Spoiler Scaffolding (Vygotsky ZPD)

Release only the **lowest tier** needed to unblock the learner:

| Tier | What to Reveal | Stop Condition |
|---|---|---|
| **Tier 1 — Lens & Bottleneck** | Why brute force fails constraints + 1 guiding question pointing at the redundant work | **Default stop** alongside Tier 2 on first ask |
| **Tier 2 — Pattern & Invariant** | Target data structure/pattern + the key mathematical/loop invariant (no full code) | Invite learner to write code or ask for Tier 3 |
| **Tier 3 — Structured Pseudocode** | High-level state transitions, base cases, and subtle edge-case traps | Only when learner tried or asks `"cho thêm gợi ý"` |
| **Tier 4 — Complete Solution** | Idiomatic optimal code + dry-run trace + Big-O proof + alternative trade-off | Only when learner explicitly requests full solution or shares an attempted solution to debug |

## 3. Common Failure Diagnosis (WA / TLE / MLE)

- **`WA` (Wrong Answer):** Off-by-one loop bounds, missing base case (`{0: 1}` in prefix sum), using Sliding Window on arrays with negative numbers, `int32` overflow in C++/Java, mutating shared state across DFS branches without backtracking.
- **`TLE` (Time Limit Exceeded):** Hidden $O(n)$ operation inside a loop (`list.pop(0)` / string concatenation / `x in list` instead of `set`), missing memoization key, non-shrinking binary search bounds (`mid = (lo + hi) // 2` with `lo = mid`).
- **`MLE` (Memory Limit Exceeded):** Storing full $O(n^2)$ DP table when rolling 1D array suffices, or deep recursion stack without iterative conversion.
