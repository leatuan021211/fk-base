---
name: fk-db-design
description: Analyse and design a database in specs/design/database/DB-*.md, covering access patterns, entities, a Mermaid ER diagram, tables, keys, constraints, indexes justified by queries, normalisation, migrations, retention and PII. Use when new data must be stored, a schema changes, queries are slow, or an engine or data model choice is needed.
---

# fk-db-design

Design from **access patterns**, not from nouns: every table, column and index exists because a
requirement reads or writes it. Copy the [template](template.md). IDs, frontmatter, VI twin and
`check.py`: `fk-workspace`.

1. **Access patterns first.** List every read and write from the REQ, TS and FLOW docs with its
   frequency, latency budget and FR.
2. **Entities and tables.** Names come from `glossary.md`. State the policy for soft delete and audit
   columns once.
3. **Integrity.** Enforce a BR in the database where it is cheap (NOT NULL, CHECK, UNIQUE, FK).
   Choose each ON DELETE on purpose. A BR that is not enforced here names the TS section that does it.
4. **Indexes.** Each one names the access pattern it serves; check the composite column order and the
   write cost.
5. **Normalise** to third normal form. A counter, copy or JSON column states why, and how it stays
   consistent.
6. **Scale:** rows now and in a year, hot rows, isolation, archiving if the volume demands it.
7. **Migrations** are ordered and reversible; on filled tables use expand → backfill → contract.
8. **PII:** mark the columns, with retention and deletion.

Engine choice and other hard-to-reverse modelling goes to `fk-adr`. Lint the diagram with
`mmdlint.py` (`fk-diagram`).

**Done when** every access pattern is served by an index or a stated scan, every BR has a place where
it is enforced, and every migration step has its reverse.
