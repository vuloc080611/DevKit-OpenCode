# Diátaxis Framework, C4 Architecture Docs & SRE Runbook Templates

Reference guide for `docs-writer`, grounded in **Daniele Procida's Diátaxis Framework**, **Google Developer Documentation Style Guide**, **Simon Brown's C4 Model**, and **Google SRE Book**.

## 1. Choose Exactly ONE Diátaxis Quadrant Before Writing

Never mix all four modes into a single sprawling document:

| Quadrant | Oriented To | User Goal | Structure / Tone |
|---|---|---|---|
| **Tutorial** | Learning (Doing) | *"Teach me step-by-step from zero to a working result."* | Guaranteed safe path, concrete commands, zero digressions into theory. |
| **How-To Guide** | Task (Doing) | *"Help me solve a specific real-world goal (e.g., rotate JWT keys)."* | Goal-focused steps assuming baseline competence; practical edge cases. |
| **Reference** | Information (Knowing) | *"Look up exact signatures, flags, status codes, or config keys."* | Dry, austere, structured tables mirroring the real codebase 1:1. |
| **Explanation** | Understanding (Knowing) | *"Explain WHY this architecture, trade-off, or algorithm works this way."* | Context, diagrams, alternatives, mental models (no step-by-step recipe). |

## 2. Architecture Overviews with the C4 Model (Simon Brown)

Zoom cleanly from coarse to fine instead of drawing one unreadable box-and-arrow spaghetti diagram:
1. **Level 1 — System Context:** Users + your system + external third-party systems (Stripe, SMTP, Auth0).
2. **Level 2 — Containers:** Deployable/runnable units (Web SPA, API Server, Worker, PostgreSQL, Redis) with protocols.
3. **Level 3 — Components:** Internal modules inside one container (`AuthController → TokenService → UserRepo`).
4. **Level 4 — Code:** Only for genuinely complex state machines or algorithms (otherwise link directly to source code!).

## 3. Google Developer Documentation Style Rules

- **Active voice, second person (`you`), present tense:** Write *"Run `pytest` to verify the fix"* instead of *"The fix can be verified by running `pytest`."*
- **Lead with the answer/command**, then explain caveats.
- **No tautological docstrings:** Document *preconditions, invariants, units, side effects, and thrown errors* — never restate what TypeScript/Python types already say.
