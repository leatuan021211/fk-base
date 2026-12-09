---
name: fk-test-db
description: Test the database layer against a real engine (PostgreSQL through Testcontainers or a test database), covering migrations (upgrade, downgrade, data preserved, matching the models), constraints (unique, foreign key, check, not null, length, precision), cascades and defaults, transactions and rollback, concurrency (races, isolation, deadlocks, optimistic locking), repository queries (filters, ordering, pagination, N+1), and data seeding and cleanup. Use when a DB doc or migration changes, when the TC doc has db, DATA or CONC cases, when repository or query code changes, or when asked to verify data integrity.
---

# fk-test-db

Prerequisite: the DB doc, which gives tables, constraints, indexes and access patterns,
and a TC catalogue. Test against **the same engine and major version as production**. An
in-memory SQLite stand-in hides real behaviour: constraint names, SQLSTATEs, locking,
types and timezone handling.

## Fixtures (pattern used by `backend/tests/conftest.py`)

| Fixture | Scope | Job |
|---|---|---|
| `database_url` | session | a `TEST_DATABASE_URL` env var, or a `PostgresContainer("postgres:17")` from testcontainers |
| `migrated_database` | session | `alembic upgrade head` once; `downgrade base` at the end, so every downgrade runs |
| `session` | function | an `AsyncSession` for repository and SQL tests |
| cleanup | function | `TRUNCATE ... RESTART IDENTITY CASCADE` after each test, **or** one outer transaction per test rolled back at the end (faster, but it cannot test commit or concurrency) |
| factories | function | `make_<entity>(**overrides)` with valid defaults; it builds related rows itself |

Rules:
- Never depend on data left by another test.
- Never use production dumps containing PII.
- Seed only what the case needs.

## Case recipes by category

| Category | Recipe |
|---|---|
| DATA: migrations | `upgrade head` from an empty DB; `downgrade base` and back up again (`upgrade → downgrade -1 → upgrade`) for the newest revision; **autogenerate shows no diff** between the models and the migrated schema; with real data, seed the old shape, upgrade, and check that the data was transformed and nothing lost (row counts, a sample of values) |
| DATA: schema | each expected table, column type, nullability, default, index and constraint name exists (query `information_schema` or `pg_catalog`), matching the DB doc |
| VAL/BV: constraints | for each constraint: one row that satisfies it, and one that violates it → the specific SQLSTATE or constraint name → the mapped application error. Unique: a duplicate, the same value in a different case (only if the index is case-insensitive), NULLs (many NULLs allowed under unique). FK: a missing parent → error; deleting a referenced parent → RESTRICT error or CASCADE removes the children. CHECK: just outside the range. NOT NULL. Length `varchar(n)`: n and n+1. `numeric(p,s)`: the max digits, and one more decimal place |
| DATA: defaults and triggers | `created_at` and `updated_at` are set by the DB; `updated_at` changes on update; generated columns; soft-delete filters |
| DATA: transactions | a failure part-way through a use case rolls back **all** writes (count before = count after); a nested savepoint failure keeps the outer work; commit makes the data visible in another session |
| CONC | two sessions insert the same unique key → one wins and the other gets the mapped conflict; read-modify-write without a lock loses an update (prove that the version column or `SELECT ... FOR UPDATE` prevents it); a deadlock or serialization failure → mapped to a retryable error; a retry with the same idempotency key → no duplicate |
| EDGE | empty table queries; Unicode or Vietnamese collation and sorting (ORDER BY name with diacritics); `timestamptz` around a DST change and across timezones; max-value ids; very large text |
| PERF: queries | each repository query returns exactly the right rows: filter, order with a deterministic tiebreaker, page slicing at the first, last and past-last page; **statement count per use case** (no N+1); `EXPLAIN` uses the intended index on a realistic row count for P1 queries |
| AUTH: data | row-level security or tenant filters: tenant A's query never returns tenant B's rows |
| REG | the row shape that caused a bug, kept as a fixture |

## Patterns (SQLAlchemy async + pytest)

```python
class TestProductConstraints:
    async def test_should_raise_name_taken_when_name_is_duplicated(self, session):        # CONC-01 / DATA
        repository = SqlAlchemyProductRepository(session)
        await repository.add(Product(name="Race"))
        with pytest.raises(ProductNameTakenError):
            await repository.add(Product(name="Race"))

    @pytest.mark.parametrize(("length", "ok"), [(120, True), (121, False)], ids=["BV-05", "BV-06"])
    async def test_should_enforce_column_length_when_value_hits_limit(self, session, length, ok):
        insert = text("INSERT INTO products (id, name) VALUES (gen_random_uuid(), :n)")
        if ok:
            await session.execute(insert, {"n": "x" * length})
        else:
            with pytest.raises(DBAPIError) as caught:
                await session.execute(insert, {"n": "x" * length})
            assert caught.value.orig.sqlstate == "22001"
```

```python
async def test_should_leave_no_rows_when_use_case_fails_midway(self, service, session, failing_stock):  # DATA-04
    before = await count(session, Order)
    with pytest.raises(StockUnavailableError):
        await service.place_order(ORDER_WITH_TWO_LINES)
    assert await count(session, Order) == before
```

```python
async def test_should_match_models_when_migrations_are_applied(self, migrated_database):  # DATA-01
    def diff(connection):
        return compare_metadata(MigrationContext.configure(connection), Base.metadata)
    async with create_async_engine(migrated_database).connect() as connection:
        assert await connection.run_sync(diff) == []
```

Count statements to catch N+1 queries:

```python
@contextmanager
def count_statements(engine):
    seen = []
    listener = lambda *args: seen.append(args[2])            # statement text
    event.listen(engine.sync_engine, "before_cursor_execute", listener)
    try:
        yield seen
    finally:
        event.remove(engine.sync_engine, "before_cursor_execute", listener)
```

For concurrency, use two independent sessions (or connections) with `asyncio.gather`. A
single session serialises the calls and proves nothing.

## Migration review checklist (before merging a revision)

- [ ] upgrade and downgrade both run on an empty DB and on a seeded DB;
- [ ] autogenerate shows no diff;
- [ ] constraint and index names follow the naming convention and match the
      constants or registry used for error mapping;
- [ ] a NOT NULL column added to a filled table has a default or a backfill
      (expand → migrate → contract);
- [ ] long locks are avoided on big tables (`CREATE INDEX CONCURRENTLY` in its own
      non-transactional step);
- [ ] destructive steps (drop or rename) are split over releases, and old code still
      works against the new schema.

## Run and report

```bash
cd backend && uv run pytest -m integration -q            # db + api levels on PostgreSQL
TEST_DATABASE_URL=postgresql+asyncpg://… uv run pytest   # reuse a running DB instead of a container
```

Record the results in the TC doc. For a CONC or DATA failure, attach the SQL and
SQLSTATE: these are P1 by default.
