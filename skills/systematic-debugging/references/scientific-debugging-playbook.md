# Scientific Debugging Playbook (Zeller & Agans)

Reference playbook for `systematic-debugging`, grounded in **Andreas Zeller (*Why Programs Fail: A Guide to Systematic Debugging*)** and **David Agans (*Debugging: The 9 Indispensable Rules*)**.

## 1. The Infection Chain Model (Andreas Zeller)

Every software failure follows a causal chain:

```text
Defect (wrong code/config)  ──►  Infection (corrupted program state)  ──►  Failure (observed crash/wrong output)
```

- **Symptom patches** mask the *Failure* (`?.`, `catch {}`, fallback values) while leaving the *Infection* spreading silently.
- **Root-cause debugging** traces backward from the observed Failure to the earliest point where program state diverged from the expected invariant (the *Defect*).

## 2. Scientific Debugging Loop (TRAFFIC)

1. **T — Track** the exact failure (command, input, env, exit code, full stack trace).
2. **R — Reproduce** deterministically in the smallest possible test case.
3. **A — Automate** & simplify the reproducer (**Delta Debugging**: cut input/config in half repeatedly until the minimal failing case remains).
4. **F — Find** possible infection origins (inspect boundaries, compare working vs failing runs, or run `git bisect` for regressions).
5. **F — Focus** on **one** falsifiable hypothesis at a time (*"If X is the defect, then observing Y must yield Z"*).
6. **I — Isolate** the infection chain by proving the hypothesis before editing production code.
7. **C — Correct** the defect + lock in a regression test so the infection chain can never recur.

## 3. Binary Search Fault Localization (`git bisect` & Boundary Splitting)

- **Regressions ("worked last week, broken today"):** Never guess across 50 commits — run `git bisect start HEAD <known-good-sha>` with a 1-line reproducer script to pinpoint the exact introducing commit in $O(\log N)$ steps.
- **Multi-layer bugs (UI → API → Service → DB):** Instrument entry/exit values at the midpoint layer first (binary search across the pipeline) rather than stepping line-by-line from line 1.

## 4. David Agans' High-Leverage Rules for AI Agents

- **Quit thinking and look:** Read actual logs, runtime values, env vars, and compiled output — do not deduce from memory.
- **Divide and conquer:** Narrow the search space by half on each diagnostic run.
- **Change one thing at a time:** If you tweak 3 variables at once, you learn nothing.
- **Check the plug (environmental sanity):** Stale build cache, wrong `.env` / DB target, unsaved file, wrong runtime version, or CRLF/path separator mismatch on Windows vs Linux.
- **If you didn't fix it, it ain't fixed:** A bug that "disappeared on retry" is a race condition or state leak, not a fix.
