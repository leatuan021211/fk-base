---
name: fk-tech-spec
description: Specify one feature's API contract, logic, errors and rollout. Use before coding, or to fix an interface between teams.
---

# fk-tech-spec

A TS is precise enough that two engineers would build compatible pieces from it. Copy the
[template](template.md) and fill every section; write "none" where nothing applies, and `TBD(…)` for
an unknown. IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

What makes a TS usable:
- **Current state** cites the code it touches as `file:line`.
- **Interfaces** are exact: method and path, request and response with types, limits and an example,
  every status and error code, auth, idempotency, paging. Tests and error classes are derived from
  this table.
- **Data** links the `DB-xxx` doc and **Logic** links the `FLOW-xxx` doc; do not copy them. Name each
  BR where it is enforced.
- **Error handling** includes timeouts, partial failure, double submit and races, each with what the
  user sees and whether to retry.
- **Security** states who may do each action on which object, and the abuse cases (enumeration, brute
  force).
- **Rollout** gives the migration order and the rollback steps.
- A choice that is hard to reverse goes to `fk-adr`; other alternatives get one line here.

**Done when** every linked FR, NFR and BR is addressed, every interface lists its error codes, and
rollback is described.
