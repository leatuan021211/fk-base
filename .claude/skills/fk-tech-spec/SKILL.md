---
name: fk-tech-spec
description: Write a technical specification in specs/design/tech-specs/TS-*.md for one feature or component, covering scope, API and interface contracts, data, logic, error handling, security, performance, observability, test strategy and rollout. Use when an approved REQ needs an implementable design, before tasks are broken down, or when an interface or contract must be fixed between teams or components.
---

# fk-tech-spec

A TS is the contract that an engineer implements and a reviewer checks against. It is
precise enough that two engineers would build compatible pieces from it. Follow the
`fk-workspace` conventions.

## Steps

1. **Scope.** State which REQ FRs and NFRs this TS covers (`links`), what it does not
   cover, and which SYS container it lives in.
2. **Current state.** Describe what exists today in the code that this touches, with
   `file:line` references.
3. **Interfaces.** Give each API endpoint, event, CLI or function boundary an exact
   contract: method and path, request and response schema with types, required fields
   and examples, status and error codes, auth, idempotency, pagination and versioning.
   Use a table plus a JSON example, or an OpenAPI or TypeScript snippet.
4. **Data.** List the entities read and written. Link the `DB-xxx` doc for the schema
   instead of duplicating it. State cache keys and TTLs.
5. **Logic.** Give the core algorithm or rules in numbered steps or pseudocode. Name
   each BR from the REQ where it is enforced. Link the `FLOW-xxx` doc for sequences.
6. **Error handling.** Make a table of failure → detection → response → user-visible
   message → retry policy. Cover timeouts, partial failures and concurrency (races,
   double submit).
7. **Security.** Cover input validation, authorisation per action, secrets, PII
   handling, and abuse cases (rate limits, enumeration).
8. **Performance.** Give the expected load and the budget per NFR, the hot paths, and
   the N+1 and index needs.
9. **Observability.** Name the logs, metrics and traces, and the alerts on them.
10. **Testing.** List the test levels and key cases. Link `EVAL-xxx`.
11. **Rollout.** Cover the feature flag, migration order, backward compatibility,
    rollback steps, and data backfill.
12. **Alternatives.** Record significant ones briefly. Hard-to-reverse choices go to
    `fk-adr`.

Use the [template](template.md). Mark any unknown `TBD(…)` and leave the gap visible.

## Completion criterion

- Every linked FR, NFR and BR is addressed in some section.
- Every interface has a full contract with error codes.
- Rollback is described.
- The VI twin is in sync, and `check.py` reports 0 errors.
