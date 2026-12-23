---
name: fk-refactor
description: Execute behaviour-preserving code improvements through a green baseline, characterisation tests, small named steps verified one by one, and large-change strategies (strangler, expand-contract, branch by abstraction). Use when implementing an approved improvement or audit candidate, or when asked to clean up, restructure, deduplicate, simplify or reorganise code without changing behaviour.
---

# fk-refactor

Refactoring changes structure, **never behaviour**. A bug fix or feature is a separate change with its
own test; report it as a follow-up.

1. **Scope.** Work from an approved candidate, TASK or explicit request. List the files, check
   `git status`, and leave unrelated changes alone.
2. **Baseline.** Run the project's real tests, linter and type checker and record the result. If it is
   red, stop and report: nothing can be proved on top of failures.
3. **Characterise** an area that has no tests through its interface: pin the *current* behaviour,
   quirks included. Raise doubtful behaviour as a question; don't fix it now.
4. **Assess** before editing:
   ```
   Critical: <what, why>   (divergent copies of one rule, behaviour-risking structure)
   High:     <what, why>   (unclear names, multi-responsibility functions, magic numbers)
   Nice:     <what, why>
   Skip:     <what, why>   (already clear; or look-alikes that encode different rules)
   Decision: <what will be done now>
   ```
5. **One named refactoring at a time** ([references/patterns.md](references/patterns.md)), with the
   focused tests and type check green after each. If a step goes red, revert it and take a smaller one
   instead of debugging forward.
6. **Large changes** use strangler, expand-migrate-contract or branch by abstraction (same file). Each
   intermediate state ships green, and a temporary shim has an owner and a removal condition.
7. **Verify:** run the full baseline again and compare it with step 2; run `fk-code-guard` on the diff.
8. **Record:** update the affected TS, DB or FLOW docs (`fk-changelog` if approved), and write an ADR
   if a reader would question the new structure. Characterisation tests that duplicate the new
   interface tests are replaced, not kept.
9. **Hand over** the branch name and `[TASK-xxx]` message (`fk-git-flow`); agents never commit.

- **DRY means knowledge, not text:** merge code only when it encodes the same rule and would change
  together.
- Validation, authorisation, data-loss protection, accessibility and tests are never loosened to get
  to green.
- Report the net effect honestly: concepts removed versus added. If complexity only moved, say so.

**Done when** the baseline and final results are both shown and equivalent.
