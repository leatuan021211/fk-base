---
name: fk-py-testing
description: Write and maintain pytest suites for the FastAPI backend, covering happy, edge and error cases with Test* classes, test_should_EXPECTATION_when_CONDITIONS names, conftest and factory fixtures, parametrize, AsyncMock built from Protocols, subtests, PostgreSQL integration tests and at least 90% branch coverage. Use when writing, updating or reviewing backend tests, when code changes, or when coverage is below the gate.
---

# fk-py-testing

## Conventions

- `class Test<Subject><Action>`, `test_should_<expectation>_when_<conditions>`. pytest collects
  only `test_should_*`, so a misnamed test **silently never runs** (pyguard TEST catches it).
- `tests/unit/`: no database. `tests/api/`: HTTP + PostgreSQL through `client` and `session`, marked
  `integration` automatically.
- When a function, schema, error, query or route changes, update the tests that import it in the
  same change (`pyguard --changed <base> --only SYNC`). Delete tests for deleted code; never weaken
  an assertion to make a test pass.
- The run fails under 90% branch coverage.

## Fixtures (`tests/conftest.py`)

| Fixture | Gives |
|---|---|
| `database_url` | `TEST_DATABASE_URL`, or a PostgreSQL container |
| `migrated_database` | `upgrade head` before the session, `downgrade base` after it |
| `settings`, `app` | the app with its lifespan; **every table is truncated on teardown** |
| `client` | `httpx.AsyncClient` over ASGI; server errors come back as responses |
| `session` | `AsyncSession` for repository tests |

Factory fixtures create data through the API (`make_product("Name")`), so it is valid by
construction.

## Patterns

```python
@pytest.fixture
def repository() -> AsyncMock:                       # built from the Protocol: a renamed or
    mock = AsyncMock(spec=ProductRepository)         # missing method fails the test
    mock.add.side_effect = lambda entity: entity
    return mock

def test_should_define_every_language_when_error_is_registered(self, subtests):
    for code, error in AppError.registry().items():  # all failures reported, not only the first
        with subtests.test(code=code):
            assert set(error.messages) == set(Language)
```

`transaction.commit.assert_not_awaited()` proves that a failed rule stored nothing.

## What each unit needs

- Every AppError it can raise, with its `code` and params, including a race that reaches the
  constraint registry and a database or external failure.
- Each limit exactly and one past it; empty and whitespace-only; Vietnamese diacritics; an update
  that changes nothing; first, last and past-last page.
- `commit` exactly once on success, never on failure.
- For a route: status, `code`, `detail` in EN and VI, `errors[]`, `Content-Language`,
  `X-Request-ID`.

Categories and techniques: `fk-test-design`. API and DB recipes: `fk-test-api`, `fk-test-db`.

## Run

```bash
uv run pytest                          # everything + coverage gate
uv run pytest -m "not integration"     # fast loop, no database
uv run pytest tests/unit/features/test_product_service.py -k name_taken --no-cov
```
