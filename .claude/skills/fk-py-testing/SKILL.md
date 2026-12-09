---
name: fk-py-testing
description: Write and maintain pytest suites for the FastAPI backend, covering happy, edge and error cases with Test* classes and test_should_EXPECTATION_when_CONDITIONS names. It uses conftest fixtures with pre-setup and teardown cleanup, factory fixtures, parametrize, AsyncMock built from Protocols, subtests, real PostgreSQL integration tests, and at least 90% line and branch coverage. Use when writing, updating or reviewing backend tests, when code changes, or when coverage is below the gate.
---

# fk-py-testing

## Conventions (pyguard TEST and SYNC enforce them)

- **Grouping:** one `class Test<Subject><Action>` per behaviour group, for example
  `TestCreateProduct`, `TestProductSchemas` or `TestNegotiateLanguage`.
- **Naming:** `test_should_<expectation>_when_<conditions>`, for example
  `test_should_raise_name_taken_when_name_exists`. pytest only collects
  `test_should_*`, so a misnamed test does not run silently.
- **Shape:** one behaviour per test; arrange, act, assert; assert the outcome
  (`code`, status, state), not the implementation.
- **Placement:**
  - `tests/unit/` has no database: services with mocks, schemas, pure functions,
    handlers.
  - `tests/api/` is HTTP + PostgreSQL, through the `client` and `session` fixtures; it
    is marked `integration` automatically.
- **Coverage:** `addopts` enforces `--cov-branch --cov-fail-under=90`. Coverage tracks
  greenlets so async SQLAlchemy lines count.
- **Updating tests:** when a function, schema, error, query or route changes, update the
  tests that import it in the same change.
  - `pyguard --changed <base> --only SYNC` fails otherwise.
  - Delete tests for deleted code.
  - Never weaken an assertion to make a test pass.

## Fixtures (tests/conftest.py)

| Fixture | Scope | Gives |
|---|---|---|
| `database_url` | session | `TEST_DATABASE_URL`, or a PostgreSQL container (testcontainers) |
| `migrated_database` | session | `alembic upgrade head` before, `downgrade base` after (tests the downgrades) |
| `settings` | function | `Settings` for the test database |
| `app` | function | app with its lifespan; **TRUNCATEs every table on teardown** |
| `client` | function | `httpx.AsyncClient` over ASGI; server errors come back as responses |
| `session` | function | `AsyncSession` for repository-level tests |

**Pre-setup:**
- **Factory fixtures** create data through the API (`make_product("Name")`), so test
  data is valid by construction.
- **Feature fixtures** prepare mocks (`repository`, `transaction`, `existing`).
- Parametrize a fixture with `@pytest.fixture(params=[...])` when every test in a class
  must run against several setups.

## Techniques

```python
@pytest.fixture
def repository() -> AsyncMock:                       # mock built from the Protocol: a renamed
    mock = AsyncMock(spec=ProductRepository)         # or missing method fails the test
    mock.add.side_effect = lambda entity: entity
    return mock

@pytest.mark.parametrize(("payload", "code"), [({}, "FIELD_REQUIRED"), ({"name": " "}, "TEXT_TOO_SHORT")])
async def test_should_return_field_code_when_payload_is_invalid(self, client, payload, code): ...

def test_should_define_every_language_when_error_is_registered(self, subtests):
    for code, error in AppError.registry().items():  # one subtest per item: all failures reported
        with subtests.test(code=code):
            assert set(error.messages) == set(Language)
```

- `transaction.commit.assert_not_awaited()` proves that a failed rule did not persist
  anything.
- `monkeypatch` handles the environment and settings; `caplog` handles log
  expectations.

## Case checklist (per unit)

Categories and techniques come from `fk-test-design`; API, DB and UI recipes come from
`fk-test-api`, `fk-test-db` and `fk-test-ui`.


- **Happy:** typical input; every optional field present and absent.
- **Edges:**
  - exactly at each limit, and one past it (min, max, max + 1);
  - empty and whitespace-only strings;
  - Unicode with Vietnamese diacritics;
  - zero, negative, and the largest value;
  - the first, middle and last page; an empty collection;
  - an unchanged update;
  - duplicates that differ only in case or spaces (when relevant).
- **Errors:** every AppError the unit can raise, asserting `code` and params; every field
  code; not found; conflicts; a race through the constraint registry; and with mocks, a
  database or external failure.
- **Side effects:** commit is called exactly once on success and never on failure; the
  repository is called with the right arguments.
- **API:** status, `code`, a translated `detail` (en and vi), `errors[].field`/`code`, the
  `Content-Language` and `X-Request-ID` headers.

## Run

```bash
uv run pytest                          # everything + coverage gate
uv run pytest -m "not integration"     # fast loop, no database
uv run pytest tests/unit/features/test_product_service.py -k name_taken --no-cov
```
