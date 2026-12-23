---
name: fk-improve-audit
description: Audit a codebase for improvement opportunities (hotspots, complexity, duplication, coupling and cycles, shallow modules, dead code, test gaps, error-handling and AI-generated code smells), each with a proof record, ranked by value, confidence and effort, written to specs/research/. Read-only. Use when asked to improve, clean up, simplify, assess the quality of, or find technical debt in a codebase or area, or before planning a refactor.
---

# fk-improve-audit

**Find the few changes that make future work cheaper, and prove each one.** "This area is already
fine" is a valid result. Read-only: `fk-refactor` makes the changes.

1. **Scope.** Cover a named area thoroughly; otherwise go where change concentrates. Read `AGENTS.md`
   and the ADRs first: never re-propose what an ADR rejected without a new reason.
2. **Measure:**

   ```bash
   S="${CLAUDE_SKILL_DIR}/.."
   python3 "$S/fk-improve-audit/scripts/hotspots.py" . --since 12.months --top 25     # churn × complexity
   python3 "$S/fk-improve-audit/scripts/dupes.py" . --min-lines 6 --top 20             # copy-paste clones
   python3 "$S/fk-diagram/scripts/deps.py" . --depth 1 --metrics                       # coupling, cycles
   ```

   Run the project's linter and type checker, and a dead-code tool if one is installed (`knip`,
   `vulture`, `deadcode`, `staticcheck`). Never install tools yourself.
3. **Read** the top hotspots and clone groups, and classify them with
   [references/smells.md](references/smells.md). Numbers are leads; reading decides.
4. **Prove** every candidate worth reporting:

   ```
   Candidate:   what to change (exact files/symbols)
   Smell:       catalogue entry + evidence (file:line, metric)
   Burden:      what it costs today (bugs, change effort, test pain); cite churn or incidents
   Change:      the move (pattern name from fk-refactor) and the end state
   Consumers:   every caller found (grep, deps); is dynamic or external use unresolved?
   Risk:        what could break; reversibility
   Proof:       the test that would catch a wrong change (exists? needs a characterisation test?)
   Value / Confidence / Effort:  H/M/L each
   ```

5. **Rank** by value × confidence ÷ effort. A proven small win outranks a speculative big one.
6. **Report** in `specs/research/RES-xxx-codebase-audit-<area>.md` and its VI twin (`fk-workspace`):
   *Summary* (top 3 and why), *Metrics* with their commands, *Candidates*, *Rejected* (keep the
   instructive ones, such as "looks duplicated but encodes two rules"), *Unknowns*.
7. **Hand off:** the user picks. A structural candidate gets an ADR, others a TASK, and a small safe
   one goes straight to `fk-refactor`.
