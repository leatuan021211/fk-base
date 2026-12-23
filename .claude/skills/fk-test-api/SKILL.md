---
name: fk-test-api
description: Write and run automated API tests with pytest and httpx, covering status, validation and error codes, headers, schema and stored side effects, plus auth and OWASP API risks (BOLA, BFLA, mass assignment), races and Schemathesis fuzzing. Use when testing an endpoint or a whole API feature, when the TC doc has api-level cases, or when asked to verify that an API behaves and fails correctly.
---

# fk-test-api

Input: a TC catalogue from `fk-test-design`, which also defines the categories; each api-level case
becomes one test. Names, fixtures and markers in `backend/` follow `fk-py-testing`.

## Rules

1. **Assert the whole contract, not only the status:** `code`, `detail` in each language
   (`Accept-Language: en` and `vi`), `errors[].field` and `.code`, headers (`Location`,
   `Content-Type: application/problem+json`, `Content-Language`, `X-Request-ID`), body schema,
   and the stored row.
2. **A negative case also proves nothing changed:** read the data back or count rows after a
   4xx or 5xx.
3. Create data through the API with factory fixtures; use the repository only when the API
   cannot. Put the TC ID in `ids=` or the docstring.
4. Mock third parties only (`respx`, or swap the client behind its Protocol), and test their
   timeout, 500 and malformed body as ERR cases.

## Cases people forget

| Category | Case |
|---|---|
| VAL | malformed JSON; wrong `Content-Type` → 415/422; unknown field; null |
| EDGE | page past the end; ids that differ only in case |
| AUTH | user A reads, updates **and** deletes user B's object → 404/403 (BOLA); normal user on an admin route → 403 (BFLA); the response omits fields the role may not see, and writing them is refused (BOPLA) |
| SEC | `id`, `role`, `owner_id`, `price`, `created_at` in the body → ignored or `FIELD_UNKNOWN`; oversized body → 413; rate limit → 429 with `Retry-After`; URL inputs cannot reach internal hosts; old or undocumented routes do not answer; no docs or `*` CORS with credentials in production |
| STATE | each **invalid** transition → its own code, state unchanged |
| CONC | two identical creates → one 201, one 409; the same idempotency key twice → one effect; stale `If-Match` or version → 409/412 |
| ERR | unexpected exception → 500 with `trace_id`, no stack trace or SQL |
| PERF | SQL statements per request stay constant as rows grow (`fk-test-db`) |

```python
async def test_should_hide_other_users_order_when_ids_are_guessed(self, client_for, make_order):
    owner, intruder = client_for("alice"), client_for("bob")                 # AUTH-03
    order = await make_order(owner)
    url = f"{URL}/{order['id']}"
    for call in (intruder.get(url), intruder.patch(url, json={"note": "x"}), intruder.delete(url)):
        assert (await call).status_code == HTTPStatus.NOT_FOUND
    assert (await owner.get(url)).json() == order                             # unchanged

async def test_should_create_once_when_requests_race(self, client):           # CONC-01
    replies = await asyncio.gather(*(client.post(URL, json={"name": "Race"}) for _ in range(2)))
    assert sorted(r.status_code for r in replies) == [HTTPStatus.CREATED, HTTPStatus.CONFLICT]
```

## Fuzz the contract

```bash
uvx schemathesis run http://localhost:8000/openapi.json --checks all --max-examples 50
```

- Use a throwaway database: it creates, changes and deletes records.
- `ST101` (server error), `ST103` (undocumented status) and `ST105` (undocumented content type)
  are defects. Fix the code or the contract.
- `ST202` (schema-valid request rejected) is a defect when the schema could state the rule
  (null, length, range), and expected for a business rule it cannot state. Read it before you
  dismiss it.
- Each defect becomes a REG case with a fixed example.

## Run and report

```bash
uv run pytest tests/api -q
uv run pytest -k "BOLA or AUTH" -q
```

Fill in *Results* in the TC doc. Every failure is a bug (report it, add a REG case) or a wrong
expectation (fix the TC doc first, and say why).
