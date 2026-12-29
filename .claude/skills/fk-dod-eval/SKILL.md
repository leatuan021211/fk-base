---
name: fk-dod-eval
description: Define what done means and how each requirement is measured, with thresholds. Use to set a definition of done or an acceptance plan.
---

# fk-dod-eval

- **DOD-001**: when is *any* task done? One checklist, inherited by every TASK.
- **EVAL-xxx**: how do we prove *this* REQ is met? The test cases themselves live in a `TC` doc
  (`fk-test-design`).

IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

## DOD-001 (created by init.sh)

Replace the placeholders with the project's real commands (`Makefile`, `package.json`, CI config).
Every line is checkable: it names a command, an artifact or a person. A task overrides a line only in
its own *Definition of done*, and says why.

## EVAL-xxx (one per REQ)

Copy the [template](template.md) and give every AC and NFR a row:
- **method** and where it runs (CI, staging, production);
- **data**: the concrete input, including edge and error data;
- **pass threshold**: binary or numeric, for example "p95 < 300 ms over 10 min at 50 rps";
- **owner** and when (every PR, nightly, pre-release).

Prefer automation; a manual check has a written script of steps. Add success metrics for after the
release, each with baseline, target and window (`TBD` when there is no baseline), and the existing
behaviour that must keep working.

**Done when** every AC and NFR has a row with a threshold, and every success metric has a target.
