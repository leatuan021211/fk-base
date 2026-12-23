---
name: fk-test-db
description: Test the database layer on a real PostgreSQL, covering migrations (upgrade, downgrade, data kept, matching the models), constraints, cascades, defaults, transactions and rollback, concurrency (races, locks, lost updates) and repository queries (filters, ordering, paging, N+1). Use when a DB doc or migration changes, when the TC doc has db, DATA or CONC cases, when repository or query code changes, or when asked to verify data integrity.
---

# fk-test-db

Input: the DB doc and a TC catalogue. Test on **the same engine and major version as
production**: SQLite hides constraint names, SQLSTATEs, locking, types and time zones.

`backend/tests/conftest.py` provides `database_url` (`TEST_DATABASE_URL` or a container),
`migrated_database` (upgrade before, downgrade after), `session`, and a TRUNCATE after each test.
Rolling back one outer transaction per test is faster, but it cannot test commit or concurrency.
Never use production dumps with personal data.

## Cases

| Category | Case |
|---|---|
| Migrations | `upgrade → downgrade -1 → upgrade` for the newest revision; **autogenerate shows no diff**; with seeded old-shape rows, the upgrade transforms them and loses none |
| Constraints | one row that satisfies and one that violates each → SQLSTATE or constraint name → the mapped application error. Unique: same value in another case, several NULLs. FK: missing parent; deleting a referenced parent. `varchar(n)`: n and n+1. `numeric(p,s)`: one more decimal place |
| Defaults | set by the DB; `updated_at` changes on update; soft-delete filters |
| Transactions | a failure part-way rolls back **all** writes; a commit is visible to another session |
| Concurrency | two sessions insert the same key → one mapped conflict; read-modify-write loses an update unless a version column or `FOR UPDATE` stops it; deadlock or serialization failure → a retryable error |
| Queries | right rows; a deterministic tiebreaker in the order; first, last and past-last page; constant statement count; `EXPLAIN` uses the intended index on realistic row counts for P1 queries |
| Edge | ORDER BY with Vietnamese diacritics; `timestamptz` across zones |
| Tenancy | tenant A's query never returns tenant B's rows |

For concurrency use **two independent sessions** with `asyncio.gather`: one session serialises the
calls and proves nothing.

```python
async def test_should_match_models_when_migrations_are_applied(self, migrated_database):     # DATA-01
    def diff(connection):
        return compare_metadata(MigrationContext.configure(connection), Base.metadata)
    async with create_async_engine(migrated_database).connect() as connection:
        assert await connection.run_sync(diff) == []

@contextmanager
def count_statements(engine):                                                                  # N+1
    seen = []
    listener = lambda *args: seen.append(args[2])
    event.listen(engine.sync_engine, "before_cursor_execute", listener)
    try:
        yield seen
    finally:
        event.remove(engine.sync_engine, "before_cursor_execute", listener)
```

## Before a revision merges

- [ ] upgrade and downgrade run on an empty **and** a seeded database
- [ ] names match the naming convention and the constants used for error mapping
- [ ] NOT NULL on a filled table has a default or backfill (expand → migrate → contract)
- [ ] big tables: `CREATE INDEX CONCURRENTLY` in its own non-transactional step
- [ ] a drop or rename is split over releases, and old code still runs on the new schema

## Run and report

```bash
cd backend && uv run pytest -m integration -q
TEST_DATABASE_URL=postgresql+asyncpg://… uv run pytest   # reuse a running database
```

Record results in the TC doc. A CONC or DATA failure is P1 by default: attach the SQL and SQLSTATE.
