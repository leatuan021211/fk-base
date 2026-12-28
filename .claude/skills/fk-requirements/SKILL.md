---
name: fk-requirements
description: "Turn an idea into a requirement with testable acceptance criteria, and define what done means and how it is measured. Use when a feature request arrives, a REQ is unclear, or a definition of done or acceptance plan is needed."
---

# fk-requirements

## Guides

Read only the guide you need. In a guide, `<fk-requirements>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| Definition of done (`DOD`), evaluation plan (`EVAL`) | [eval/guide.md](eval/guide.md) |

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
