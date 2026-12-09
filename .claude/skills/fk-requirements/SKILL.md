---
name: fk-requirements
description: Capture and analyse a requirement into specs/requirements/REQ-*.md, covering problem, goals, users, functional and non-functional requirements, business rules, testable acceptance criteria and open questions. Use when a new feature, change request, bug-as-requirement or raw idea arrives, or when an existing REQ needs refining.
---

# fk-requirements

Turn a raw request into a **testable** requirement that a designer, an engineer and a
tester would all read the same way. Follow the `fk-workspace` conventions for the ID,
frontmatter, VI twin and changelog.

## Steps

1. **Capture verbatim.** Paste the raw request, its source and its date into *Raw
   request*. Never edit this section later.
2. **Look before you ask.** Read the existing REQs, `glossary.md`, the ADRs and the
   code that bears on the request. Note overlaps or conflicts with existing REQs.
3. **Analyse** into the [template](template.md) sections:
   - *Problem* and *Goals* say why. *Non-goals* fence the scope.
   - *Users & roles* lists who acts, with their permissions.
   - *Functional requirements* are numbered `FR-1…`. Each one is a single behaviour,
     written "The system shall …", with a MoSCoW priority.
   - *Non-functional requirements* are numbered `NFR-1…`. Each is **quantified**: a
     number and a unit, measured where and how. For example, "p95 < 300 ms at 50 rps"
     rather than "fast".
   - *Business rules* are numbered `BR-1…`. They are domain invariants such as limits,
     formulas and permissions.
   - *Acceptance criteria* are numbered `AC-1…`, written Given/When/Then. Each one names
     the FR, NFR or BR it proves. Cover the happy path, at least one error path, and
     the edge cases.
4. **Hunt ambiguity.** Flag vague words (fast, easy, secure, flexible, etc., some,
   usually, user-friendly, appropriate, support). Either quantify them or turn them into
   `TBD(question)` under *Open questions*.
5. **Quality gate** for each FR:
   - It is atomic, unambiguous, testable and feasible.
   - It does not conflict with other REQs or ADRs.
   - It describes *what*, not *how*. Implementation ideas go in *Notes for design*.
6. **Glossary.** Add every new domain term to `glossary.md` and `glossary.vi.md`.
7. Set `status: review`, write the VI twin, and run `check.py`.

## Splitting

Split a request into several REQs when parts can ship and be accepted independently,
when they serve different users, or when one REQ would exceed about 10 FRs. Each piece
links its siblings in *Dependencies*.

## Completion criterion

- Every FR is covered by at least one AC.
- Every NFR has a number and a measurement method.
- Every vague word is quantified or listed as an open question.
- The VI twin is in sync, and `check.py` reports 0 errors.

Report the open questions back to the caller as numbered questions, each with a
recommended answer.
