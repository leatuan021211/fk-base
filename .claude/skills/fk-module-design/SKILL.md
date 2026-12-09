---
name: fk-module-design
description: Design a module's interface for depth (much behaviour behind a small interface), choosing where its seam goes, how its dependencies are injected and tested, and comparing radically different interface designs in parallel ("design it twice"). Use when designing a new module or API, when a module is shallow, leaky or hard to test, when deciding where a seam or abstraction belongs, or before a refactor that reshapes interfaces.
---

# fk-module-design

This skill draws on Ousterhout's *A Philosophy of Software Design* (deep modules,
design it twice), on Feathers' *seams*, and on the `codebase-design` vocabulary from
mattpocock/skills.

## Vocabulary (use these exact words)

- **Module**: anything with an interface and an implementation (a function, class,
  package or slice).
- **Interface**: everything a caller must know: the types, plus invariants, ordering,
  errors, configuration and performance.
- **Depth**: behaviour available per unit of interface learned. A module is **deep**
  when a small interface hides a lot of behaviour, and **shallow** when its interface
  is about as complex as its body.
- **Seam**: the place where behaviour can be swapped without editing there. This is
  where the interface lives.
- **Adapter**: a concrete implementation plugged in at a seam.
- **Leverage** (what callers gain) and **locality** (change concentrates in one
  place).

## Principles

- **Deletion test.** Imagine deleting the module. If the complexity vanishes, it was a
  pass-through. If it reappears in N callers, it was earning its keep.
- **The interface is the test surface.** Tests call what callers call. Needing to test
  past the interface means the module has the wrong shape.
- **One adapter is a hypothetical seam; two adapters (for example production and test)
  make a real one.** Don't add a port with nothing varying behind it.
- **Pull complexity down.** The module handles the defaults, retries and edge cases so
  callers don't repeat them.
- **Define errors out of existence** where you can, through idempotent operations and
  sensible empty results, instead of adding exception paths for every caller.
- **Information hiding.** Expose decisions callers need, never decisions likely to
  change (storage format, vendor, algorithm).

## Dependency categories (decide how to test across the seam)

| Category | Example | Strategy |
|---|---|---|
| In-process | pure logic, in-memory state | merge into one module; test directly |
| Local stand-in exists | Postgres → PGLite or testcontainers, filesystem → temp dir | keep the seam internal; test with the stand-in |
| Remote but owned | your own service | a port at the seam; an HTTP adapter in production, in-memory in tests |
| Third party | Stripe, an email API | inject a port; a fake or mock adapter in tests |

## Steps

1. **Frame.** Name the callers and what each one needs. Name the constraints, the
   dependency category of each dependency, and what must stay hidden. Ground the
   framing in the code with `file:line`.
2. **Design it twice (or 3 times).** Produce **radically different** interfaces.
   - When the Agent tool is available, spawn parallel sub-agents in the same turn,
     each with the same technical brief and one constraint:
     - (a) minimal: 1-3 entry points;
     - (b) the common caller's case is trivial;
     - (c) flexible and extensible;
     - (d) ports and adapters.
   - Otherwise, draft them yourself, one after another.
3. **Each design gives:**
   - the interface (signatures, invariants, errors, ordering),
   - a caller usage example,
   - what it hides,
   - the adapters and the test strategy,
   - where its leverage is thin.
4. **Compare** them on depth, locality, seam placement, testability and migration cost
   from today's code. Recommend one, or a hybrid, with the deciding reason.
5. **Record.** Write the chosen interface into the TS doc's *Interfaces* section (or a
   new TS). Write an ADR if the choice is hard to reverse or surprising. Old tests on
   shallow pieces get replaced by tests at the new interface. Do not layer new tests
   on top of the old ones.

## Completion criterion

- At least 2 genuinely different designs were compared.
- The chosen interface lists its errors and invariants, has a usage example, and has a
  test strategy per dependency category.
- It passes the deletion test.
- The TS/ADR is updated, and `check.py` reports 0 errors.
