---
name: fk-improve-audit
description: Audit a codebase for improvement opportunities (hotspots, complexity, duplication, coupling and cycles, shallow modules, dead code, test gaps, error-handling and AI-generated code smells), each with a proof record, ranked by value, confidence and effort, written to specs/research/. Read-only. Use when asked to improve, clean up, simplify, assess the quality of, or find technical debt in a codebase or area, or before planning a refactor.
---

# fk-improve-audit

**Find the few changes that make future work cheaper, and prove each one.** The goal
is fewer concepts and less coupling where the code *changes*, not prettier code
everywhere. "This area is already fine" is a valid result. This skill is read-only;
execution happens in `fk-refactor`.

Set the script paths once per shell:
```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-improve-audit" ] && AUD="$b/fk-improve-audit/scripts" DG="$b/fk-diagram/scripts" FF="$b/fk-find/scripts/ff.py" && break; done
```

## Steps

1. **Scope.** If the user named an area, cover it thoroughly. Otherwise focus on where
   change concentrates (the hotspots). Read `AGENTS.md`, the ADRs (never re-propose
   what an ADR rejected without a new reason) and the as-is SYS doc if one exists.
2. **Measure.** Run these in parallel (`$AUD` = this skill's `scripts/`; `$DG` =
   fk-diagram `scripts/`):

   ```bash
   python3 "$AUD/hotspots.py" . --since 12.months --top 25     # churn × complexity
   python3 "$AUD/dupes.py" . --min-lines 6 --top 20             # copy-paste clones
   python3 "$DG/deps.py" . --depth 1 --metrics                  # coupling, cycles
   ```

   Also run the project's own linter and type checker, plus any dead-code tool already
   installed (`knip`/`ts-prune`, `vulture`, `deadcode`, `staticcheck`). Check the
   command list in `AGENTS.md`; never install tools yourself.
3. **Inspect** the top hotspots and the clone groups by reading the code. Classify the
   findings with the smell catalogue in
   [references/smells.md](references/smells.md). Numbers are leads; reading decides.
4. **Proof record** for every candidate worth reporting:

   ```
   Candidate:   what to change (exact files/symbols)
   Smell:       catalogue entry + evidence (file:line, metric)
   Burden:      what it costs today (bugs, change effort, onboarding, test pain) — cite churn/incidents if any
   Change:      the proposed move (pattern name from fk-refactor) and the end state
   Consumers:   every caller/reader found (grep, deps) — dynamic or external use unresolved?
   Risk:        what could break; reversibility
   Proof:       the test/check that would catch a wrong change (exists? needs characterization test?)
   Value / Confidence / Effort:  H/M/L each
   ```

5. **Rank** by value × confidence ÷ effort. A proven small win outranks a speculative
   big one. Keep the rejected candidates that teach something (for example "looks
   duplicated but encodes two different rules").
6. **Report.** Write `specs/research/RES-xxx-codebase-audit-<area>.md` and its VI twin,
   with these sections:
   - *Summary*: the top 3 picks and why;
   - *Metrics*: hotspots, duplication %, cycles;
   - *Candidates*: the ranked proof records;
   - *Rejected*;
   - *Unknowns*: the facts needed to decide.

   Add a `fk-diagram` before/after sketch for structural candidates.
7. **Hand off.** The user picks the candidates. Each chosen one becomes an ADR (if
   structural), a TASK (via the planner), or goes directly to `fk-refactor` if it is
   small and safe.

## Completion criterion

- The measurement outputs are included, with their commands.
- Every reported candidate has a full proof record.
- The ranking is explicit.
- The rejected and unknown items are listed.
- The RES doc pair passes `check.py`.
- No code was changed.
