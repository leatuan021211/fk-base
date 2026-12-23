---
name: fk-module-design
description: Design a module's interface for depth (much behaviour behind a small interface), choosing where its seam goes, how its dependencies are injected and tested, and comparing radically different designs ("design it twice"). Use when designing a new module or API, when a module is shallow, leaky or hard to test, when deciding where a seam or abstraction belongs, or before a refactor that reshapes interfaces.
---

# fk-module-design

From Ousterhout's *A Philosophy of Software Design* and Feathers' *seams*. Words, used exactly:
**interface** = everything a caller must know (types, invariants, ordering, errors, configuration,
performance); **depth** = behaviour per unit of interface; **seam** = where behaviour can be swapped
without editing there; **adapter** = an implementation plugged in at a seam.

## Tests for a design

- **Deletion:** imagine deleting the module. If the complexity vanishes, it was a pass-through. If it
  reappears in N callers, it earns its keep.
- **The interface is the test surface.** Needing to test past it means the module has the wrong shape.
- **One adapter is a hypothetical seam; two make a real one** (production and test count).
- **Complexity goes down:** defaults, retries and edge cases live inside, not in each caller.
- **Define errors out of existence** with idempotent operations and sensible empty results.
- **Hide what is likely to change:** storage format, vendor, algorithm.

| Dependency | Strategy |
|---|---|
| in-process logic or state | merge into one module; test directly |
| a local stand-in exists (Postgres → testcontainers, files → temp dir) | keep the seam internal; test with the stand-in |
| remote but owned | a port; HTTP adapter in production, in-memory in tests |
| third party | inject a port; a fake adapter in tests |

## Steps

1. **Frame** it in the code with `file:line`: the callers and what each needs, the constraints, the
   category of each dependency, and what must stay hidden.
2. **Design it twice, or more, radically differently:** (a) 1-3 entry points; (b) the common caller's
   case is trivial; (c) flexible; (d) ports and adapters. With the Agent tool, give each constraint to
   a parallel sub-agent with the same brief; otherwise draft them one after another.
3. **For each:** signatures with invariants, errors and ordering; a caller example; what it hides;
   adapters and tests; where its leverage is thin.
4. **Compare** on depth, locality, seam placement, testability and migration cost. Recommend one, or a
   hybrid, with the deciding reason.
5. **Record** it in the TS *Interfaces* section, with an ADR if it is hard to reverse or surprising.
   Tests at the new interface **replace** the old ones on shallow pieces; do not layer them.

**Done when** at least two genuinely different designs were compared and the chosen one passes the
deletion test.
