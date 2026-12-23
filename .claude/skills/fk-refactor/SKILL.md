---
name: fk-refactor
description: Execute behaviour-preserving code improvements safely through a green baseline, characterisation tests, small named refactoring steps verified after each one, a Critical/High/Nice/Skip assessment, large-change strategies (strangler, expand-contract, branch by abstraction) and spec updates. Use when implementing an approved improvement or audit candidate, or when asked to clean up, restructure, deduplicate, simplify or reorganise code without changing behaviour.
---

# fk-refactor

Refactoring changes structure, **never behaviour**. A bug fix or a feature is a
separate change with its own test. Small steps, green after each one.

## Steps

1. **Authority and scope.** Work from an approved audit candidate, TASK, or an explicit
   user request. List the files in scope, and leave unrelated changes in the working
   tree untouched (check `git status` first).
2. **Baseline.** Find the real test, lint and typecheck commands (`AGENTS.md`, the
   manifests). Run them and record the result.
   - If the baseline is red, stop and report. You cannot prove that a refactor
     preserved behaviour on top of failures.
3. **Characterise** when the area has no tests through its interface. Write tests that
   pin the *current* observable behaviour, including its quirks, at the interface
   callers use. Mark the doubtful behaviours as questions; don't "fix" them now.
4. **Assess** before editing. List every candidate change as:
   ```
   Critical: <what, why>   (divergent copies of one rule, behaviour-risking structure)
   High:     <what, why>   (unclear names, multi-responsibility functions, magic numbers)
   Nice:     <what, why>
   Skip:     <what, why>   (already clear; or look-alikes that encode different rules)
   Decision: <what will be done now>
   ```
5. **Step.** Apply one named refactoring at a time from
   [references/patterns.md](references/patterns.md). After each step, run the focused
   tests and the typecheck, and keep them green. If a step goes red, revert it and take
   a smaller step instead of debugging forward.
6. **Large changes.** When a change spans many callers or cannot land at once, use
   strangler, expand-migrate-contract, or branch by abstraction (see
   [references/patterns.md](references/patterns.md)). Each intermediate state must ship
   green. Give any temporary compatibility shim an owner and a removal condition.
7. **Verify.** Run the full baseline commands again and compare them with step 2. Run
   `fk-code-guard` on the diff. Claim "behaviour preserved" only with that evidence
   (`fk-verify`).
8. **Record.**
   - Update the affected TS, DB or FLOW docs. If a doc was already approved, also run
     `fk-changelog`.
   - Write an ADR if the structure changed in a way a reader would question.
   - Remove the temporary characterisation tests that duplicate the new interface
     tests: replace them, don't layer them.
9. **Hand over the commit.** Agents never commit: give the branch name and a
   `[TASK-xxx] <Imperative summary>` message (`fk-git-flow`), and the main session commits
   with the user's approval. Never mix refactoring with behaviour changes in one commit.

## Guardrails

- **DRY means knowledge, not text.** Merge code only when it encodes the same rule
  and would change together.
- Leave security, validation, data-loss protection and accessibility checks as they
  are, unless removing one is the explicit, approved goal.
- Never disable, skip or loosen a test to get to green.
- Report the net effect honestly, as concepts or indirections removed versus added. If
  the result only moved complexity, say so.

## Completion criterion

- The baseline and final results are both shown and equivalent.
- The assessment lines and Decision are reported.
- Every step is named.
- `fk-code-guard` is clean.
- The docs are updated, and no behaviour change is mixed in.
