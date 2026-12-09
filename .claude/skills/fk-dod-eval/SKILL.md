---
name: fk-dod-eval
description: Define completion conditions and evaluation methods in specs/quality/, covering the project-wide definition of done (DOD-001) and per-requirement evaluation plans (EVAL-*) that map each acceptance criterion to a test method, data, tool and pass threshold. Use when a REQ is approved, when tasks need a done criterion, or when asked how something will be tested, measured or accepted.
---

# fk-dod-eval

Two documents answer two questions:
- **DOD-001**: when is *any* task done? It is a project-wide checklist, inherited by
  every TASK.
- **EVAL-xxx**: how do we prove that *this* requirement is met? It maps each AC and NFR
  of a REQ to a concrete check.

Follow the `fk-workspace` conventions.

## DOD-001 (maintain; init.sh creates it)

1. Replace `<test command>` and the other placeholders with the project's real commands.
   Find them in `package.json`, `Makefile`, the CI config and similar files. If none
   exist, leave a TBD.
2. Every line must be **checkable**: it names a command, an artifact or a person.
3. A task may override a line only in its own *Definition of done*, and must say why.

## EVAL-xxx (one per REQ, or one per group of tightly coupled REQs)

1. Read the REQ's FRs, NFRs and ACs. Set `links: [REQ-xxx]`.
2. For every AC and every NFR, fill one row of the [template](template.md):
   - **Method**: unit, integration, e2e, contract, load, security scan, manual
     exploratory, usability test, or analytics metric.
   - **Level**: where the check runs (CI, staging, production).
   - **Data / fixture**: the concrete input, including edge and error data.
   - **Pass threshold**: binary or numeric, e.g. "p95 < 300 ms over 10 min at 50 rps".
   - **Owner** and **when** it runs (every PR, nightly, pre-release).
3. Add **success metrics** for the outcome after release (adoption, error rate,
   conversion), each with a baseline, a target and a time window. Use TBD when there is
   no baseline.
4. Add **regression scope**: existing behaviour that must keep working.
5. Prefer automation over manual checks. Give every manual check a written script of
   steps.
6. The individual test cases (by category, with inputs and expected results) live in a
   `TC` doc made with `fk-test-design`; EVAL stays at the level of method and threshold.

## Completion criterion

- Every AC and NFR of the linked REQ has a row with a method and a numeric or binary
  threshold.
- Success metrics have a target.
- `check.py` reports 0 errors.
