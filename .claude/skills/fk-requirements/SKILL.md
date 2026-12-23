---
name: fk-requirements
description: Capture and analyse a requirement into specs/requirements/REQ-*.md, covering problem, goals, users, functional and non-functional requirements, business rules, testable acceptance criteria and open questions. Use when a new feature, change request, bug-as-requirement or raw idea arrives, or when an existing REQ needs refining.
---

# fk-requirements

Turn a raw request into a requirement that a designer, an engineer and a tester read the same way.
IDs, frontmatter, VI twin and `check.py`: `fk-workspace`.

1. **Capture verbatim** in *Raw request*, with source and date. Never edit that section later.
2. **Look before you ask:** existing REQs, `glossary.md`, ADRs and the code. Note overlaps and
   conflicts.
3. **Fill the [template](template.md).**
   - An FR is one behaviour, says *what* and not *how*, and has a MoSCoW priority. Implementation
     ideas go in *Notes for design*.
   - An NFR has a number, a unit and how it is measured: "p95 < 300 ms at 50 rps", not "fast".
   - An AC is Given/When/Then and names the FR, NFR or BR it proves. Cover the happy path, at least
     one error path and the edges.
4. **Hunt vague words** (fast, easy, secure, flexible, etc., some, usually, support). Quantify each
   one or turn it into `TBD(question)` under *Open questions*.
5. Add new domain terms to `glossary.md` and `glossary.vi.md`.

Split into several REQs when parts can ship and be accepted separately, serve different users, or
exceed about 10 FRs. Link the siblings in *Dependencies*.

**Done when** every FR has an AC, every NFR has a number, no vague word is left unmarked, and the doc
is at `status: review`. Return the open questions numbered, each with a recommended answer.
