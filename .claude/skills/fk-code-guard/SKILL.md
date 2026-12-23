---
name: fk-code-guard
description: Quality gate for code that was just written, generated or refactored, checking intent-revealing names, function size and complexity, error handling, boundary validation, speculative generality, unverified APIs, fake success paths, dead code, duplication of knowledge, consistency with the codebase's patterns, and tests that actually catch the mistake. Use right after writing or changing non-trivial code, before presenting or committing it, or when asked to review a diff for quality.
---

# fk-code-guard

Run a guard pass over the **diff**, not the whole repo. Fix the violations before
presenting the work. In review-only mode, report the findings as `file:line`,
severity, problem and fix, and edit nothing.

This draws on Clean Code, SOLID, DRY/KISS/YAGNI and McCabe, and on the known failure
modes of LLM-written code (as catalogued in amElnagdy/guard-skills `clean-code-guard`).

## Checklist (each line is a yes/no over the diff)

**Fit the codebase**
- [ ] I read the file I edited, one neighbour, and `AGENTS.md`. The change uses the
      existing helpers, error types, logging and patterns. There is no second way of
      doing the same thing.
- [ ] No new dependency was added for something the standard library, an existing
      dependency, or a few lines can do.
- [ ] Every imported API or method exists in the *installed* version. I checked the
      lockfile, the type definitions or the source; I did not trust memory.

**Shape**
- [ ] Names say why the thing exists. No `data`, `result2`, `helper`, `manager`,
      `utils`, or `handle*`/`process*` without a qualifier.
- [ ] Functions do one thing at one level of abstraction, within the project's own
      linter limits (Python here: pyguard, `[tool.pyguard]`). Where no linter sets one,
      use nesting ≤ 3, ≤ 5 parameters, about 40 lines and cyclomatic ≤ 10.
- [ ] No boolean flag parameters (split the function or use an object).
- [ ] Each function either returns a value or causes an effect, not both, unless the
      convention says otherwise.

**Errors and boundaries**
- [ ] No broad catch that swallows errors or returns a fake empty success. Catch only
      what you can recover from; otherwise let the error propagate.
- [ ] Untrusted input (requests, files, environment, cross-process messages) is
      validated at the boundary. Inside the boundary, no redundant checks on values
      the types already guarantee.

**Honesty**
- [ ] No hard-coded "ok" responses, canned data or mocks in production paths. Anything
      unimplemented fails explicitly.
- [ ] No test was skipped, weakened or rewritten to match wrong output.

**Necessity**
- [ ] Nothing speculative: no options, flags, interfaces, factories or config without
      a present-day caller.
- [ ] No dead code: unused imports, symbols, branches and commented-out code are
      removed.
- [ ] No duplicated *knowledge*. Each rule or constant has one owner, and look-alikes
      that encode different rules stay separate.
- [ ] Comments explain *why*. No comments that narrate the code or number its steps.

**Tests**
- [ ] Each new behaviour has a test that would fail if the behaviour broke. I named
      the mistake each test catches.
- [ ] Tests go through the module's interface and assert outcomes, not internals.
- [ ] The edge cases were enumerated (empty, one, many, boundary, invalid, concurrent)
      and covered, or deliberately skipped with a reason.

**Mechanics**
- [ ] The project's formatter, linter, typecheck and tests ran on the change, with
      their results shown.

## Output

- **Guard pass:** "fk-code-guard: N issues fixed (list), checks run (commands →
  results)".
- **Review mode:** one line per finding, `path:line: <severity>: <problem>. <fix>.`,
  ordered by severity, ending with the checks run.

## Completion criterion

Every checklist line passes or is explicitly waived with a reason, and the project's
own checks are green on the diff.
