---
name: fk-db-design
description: Analyse and design a database in specs/design/database/DB-*.md, covering access patterns, entities, a Mermaid ER diagram, table and column specs, keys, constraints, indexes justified by queries, normalisation, migrations, retention and PII. Use when new data must be stored, a schema changes, queries are slow, or an engine or data model choice is needed.
---

# fk-db-design

Design from **access patterns**, not from nouns. Every table, column and index exists
because a requirement reads or writes it. Follow the `fk-workspace` conventions.

## Steps

1. **Access patterns first.** From the REQ, TS and FLOW docs, list every read and write
   in a table: the query in plain words, its frequency, its latency budget (NFR), its
   cardinality, and which FR it serves.
2. **Entities and relationships.** List the entities with their identity and
   lifecycle. Name the relationships with cardinality. Draw a Mermaid `erDiagram`. Use
   the domain terms from `glossary.md`.
3. **Tables.** For each table, list every column with its type, nullability, default,
   constraint (PK, FK, UNIQUE, CHECK) and meaning. Give the naming convention once.
   State the soft-delete and audit columns policy.
4. **Integrity.** Enforce business rules (BR-x) in the database where they are cheap to
   enforce: NOT NULL, CHECK, UNIQUE, FK with an ON DELETE behaviour chosen deliberately.
5. **Indexes.** Each index names the access pattern it serves. Check the composite
   column order and the write cost. Unused indexes are deleted, not kept "just in
   case".
6. **Normalisation.** Default to third normal form. Any denormalisation (counters,
   JSON columns, copies) states its reason, how it is kept consistent, and its NFR.
7. **Scale and concurrency.** Cover expected row counts and growth, hot rows, locking
   and isolation needs, and partitioning or archiving if the volume demands it.
8. **Migrations.** Give ordered, reversible steps. Prefer expand → backfill → contract
   for zero downtime. Include the rollback for each step.
9. **Data governance.** Mark PII columns. Cover encryption, retention and deletion
   (right to be forgotten), backups, and seed or test data.
10. **Engine choice** (SQL, document, key-value) and other hard-to-reverse modelling
    choices go to `fk-adr`.

Use the [template](template.md).

## Diagrams

Write them with `fk-diagram`, then run `mmdlint.py` on the doc; it must report 0 errors.

## Completion criterion

- Every access pattern is served by the schema and an index, or by a stated scan.
- Every BR is either enforced in the database or the TS says where it is enforced.
- Migrations are reversible.
- PII is marked.
- The VI twin is in sync, and `check.py` reports 0 errors.
