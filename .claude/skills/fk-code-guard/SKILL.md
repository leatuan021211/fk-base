---
name: fk-code-guard
description: Quality gate for code that was just written, generated or refactored, checking names, size, error handling, boundary validation, speculative generality, unverified APIs, fake success paths, dead code, duplicated knowledge, fit with the codebase's patterns, and tests that actually catch the mistake. Use right after writing or changing non-trivial code, before presenting or committing it, or when asked to review a diff for quality.
---

# fk-code-guard

Check the **diff**, not the whole repo. Fix violations before presenting the work; in review-only mode
report them and edit nothing. Run the project's own formatter, linter, type checker and tests first:
this list is for what they miss.

**Fits the codebase**
- [ ] It uses the existing helpers, error types and patterns: no second way of doing the same thing.
      I read one neighbouring file and `AGENTS.md`.
- [ ] No new dependency for what the standard library, an installed package or a few lines can do.
- [ ] Every API I call exists in the *installed* version (lockfile, types or source, not memory).

**Honest**
- [ ] No hard-coded "ok", canned data or mock in a production path; anything unimplemented fails
      explicitly.
- [ ] No broad catch that swallows an error or returns a fake empty success.
- [ ] No test was skipped, weakened or rewritten to match wrong output.

**Necessary**
- [ ] No option, flag, interface, factory or config without a present-day caller. No boolean flag
      parameter.
- [ ] Each rule or constant has one owner; look-alikes that encode different rules stay separate.
- [ ] No unused or commented-out code. Comments explain *why*, never narrate or number steps.

**Clear**
- [ ] Names say why the thing exists: no bare `data`, `helper`, `manager`, `utils`, `handle*`,
      `process*`.
- [ ] A function does one thing, within the project's linter limits (without one: nesting ≤ 3, ≤ 5
      parameters, about 40 lines, cyclomatic ≤ 10).
- [ ] Untrusted input is validated at the boundary, and not checked again inside it.

**Tested**
- [ ] Each new behaviour has a test that would fail if it broke; I can name the mistake it catches.
- [ ] Tests go through the module's interface and assert outcomes.
- [ ] Empty, one, many, limit, invalid and concurrent cases are covered, or skipped with a reason.

**Output:** "fk-code-guard: N issues fixed (list), checks run (command → result)"; in review mode one
line per finding, `path:line: <severity>: <problem>. <fix>.`, worst first. Waive a line only with a
reason.
