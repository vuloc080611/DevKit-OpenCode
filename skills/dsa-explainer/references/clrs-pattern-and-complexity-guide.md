# CLRS Pattern Recognition, Loop Invariants & Complexity Reference

Reference guide for `dsa-explainer`, grounded in **CLRS (*Introduction to Algorithms*, 4th ed.)**, **Steven Skiena (*The Algorithm Design Manual*)**, **Sedgewick & Wayne (*Algorithms*, 4th ed.)**, and **Antti Laaksonen (*Competitive Programmer's Handbook*)**.

## 1. Proving Algorithm Correctness via Loop Invariants (CLRS)

For non-trivial loops (binary search, sliding window, Dijkstra, partition), teach correctness in 3 crisp lines:
1. **Initialization:** The invariant holds before the first iteration (e.g., search answer lies in `[lo, hi]`).
2. **Maintenance:** If the invariant holds before iteration $k$, it still holds after iteration $k$ (e.g., shrinking `lo = mid + 1` or `hi = mid` never discards the valid boundary).
3. **Termination:** When the loop ends (`lo == hi`), the invariant guarantees the exact answer (and loop progress guarantees termination — no infinite loop!).

## 2. Three Amortized Analysis Lenses (CLRS Ch. 16)

When explaining why a structure with occasional expensive operations is still $O(1)$ amortized:
- **Aggregate Method:** Total cost of $n$ operations $\le c \cdot n \implies O(1)$ per op (e.g., Monotonic Stack: each element pushed once and popped at most once $\le 2n$ ops).
- **Accounting Method:** Pre-pay "credits" on cheap ops (e.g., dynamic array `append` pays 3 credits: 1 to insert, 2 saved for future doubling copy).
- **Potential Method:** Define a potential energy $\Phi(D_i) \ge 0$ (e.g., stack size or tree height) measuring stored work.

## 3. Constraint-to-Algorithm Signal Table (Skiena & Laaksonen)

| Input Signal / Constraint | Candidate Pattern | Typical Complexity |
|---|---|---|
| Sorted array / monotonic predicate (`F..F, T..T`) | Binary Search on Index or Answer | $O(\log n)$ or $O(n \log V)$ |
| Contiguous subarray with **non-negative** numbers | Sliding Window / Two Pointers | $O(n)$ |
| Contiguous subarray with **negative** numbers | Prefix Sum + Hash Map | $O(n)$ |
| Next greater/smaller element / histogram area | Monotonic Stack / Deque | $O(n)$ |
| Unweighted shortest path / minimum hops | BFS (Queue) | $O(V + E)$ |
| Non-negative weighted shortest path | Dijkstra (Min-Heap) | $O((V + E) \log V)$ |
| Negative weights / cycle detection | Bellman-Ford | $O(V \cdot E)$ |
| Dynamic connectivity / Kruskal MST | Disjoint Set Union (Path Compression + Union by Rank) | $O(\alpha(n))$ amortized |
| Overlapping subproblems + optimal substructure | Dynamic Programming (Top-Down Memo / Bottom-Up Table) | $O(\text{states} \times \text{transitions})$ |
