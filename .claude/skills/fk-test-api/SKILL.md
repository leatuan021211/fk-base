---
name: fk-test-api
description: Write and run automated tests for HTTP and JSON APIs, covering happy, validation, boundary, edge, business-rule, error, auth, security, state, concurrency and contract cases. It checks status, error codes, messages, headers, schema and persisted side effects. It uses pytest and httpx (with or without the FastAPI ASGI transport), factory fixtures, mocks for third parties, OWASP API Top 10 checks (BOLA, BFLA, mass assignment, resource limits), and schema-driven fuzzing with Schemathesis. Use when testing an endpoint or a whole API feature, when the TC doc has api-level cases, or when asked to verify that an API behaves and fails correctly.
---

# fk-test-api

Prerequisite: a TC catalogue from `fk-test-design`. Each api-level case becomes one test.
The examples use pytest + httpx (the `backend/` project); the same rules apply to any
stack.

## Rules

1. **One case, one test**, named `test_should_<expectation>_when_<conditions>` inside a
   `class Test<Feature><Action>Api`. Put the TC ID in the docstring or an `ids=`
   parameter so the catalogue can link to it.
2. **Arrange through public paths.** Create data with factory fixtures that call the API,
   or the repository when the API cannot. Never edit rows by hand unless the case is
   about the database.
3. **Assert the whole contract, not just the status:**
   - status;
   - `code`;
   - `detail` in each language;
   - `errors[].field` and `errors[].code`;
   - headers (`Location`, `Content-Type: application/problem+json`, `Content-Language`,
     `X-Request-ID`);
   - the body schema;
   - **the side effect**: rows created, unchanged or deleted; events emitted once or
     never.
4. **Negative cases also prove nothing changed.** Read the data back, or count rows,
   after a 4xx or 5xx.
5. **Isolation:**
   - each test starts from a clean state (truncate or a transaction rollback);
   - no ordering between tests;
   - no shared mutable fixtures;
   - parallel runs are safe.
6. **No real third parties.** Mock outbound HTTP (`respx`, `pytest-httpx`), or swap the
   client behind its Protocol. Test their failures as ERR cases: timeout, 500, malformed
   body.
7. **Deterministic:** freeze time (`time-machine`/`freezegun`), seed random data, never
   `sleep`, and poll with a timeout for async effects.

## Case recipes by category

| Category | Recipe |
|---|---|
| HP | typical valid payload → 2xx; the body equals the input after normalisation; `Location` header on 201; a GET afterwards returns the same |
| ALT | each optional field present or absent; each enum value; each valid role |
| VAL | one invalid field per test (parametrize): missing, wrong type, bad format, unknown field, null; malformed JSON; wrong `Content-Type` → 415/422 |
| BV | rows from `boundaries.py`: min-1, min, max, max+1 for lengths, numbers, page and size, dates, list sizes |
| EDGE | Unicode or Vietnamese text and emoji; trimmed spaces; empty collection; the last page; a large but allowed payload; ids that differ only in case |
| RULE | each domain rule → its own 409/422 `code`; data unchanged |
| ERR | not found (a well-formed id that does not exist); conflict; dependency down (mock raises) → 503; DB unavailable; unexpected exception → 500 with `trace_id` and no stack trace or SQL in the body |
| AUTH | no token → 401; bad or expired token → 401; user A reads, updates or deletes **user B's** object → 404/403 (**BOLA**); normal user on an admin function → 403 (**BFLA**); the response omits fields the role may not see (**BOPLA**) |
| SEC | mass assignment: send `id`, `role`, `owner_id`, `price`, `created_at` → ignored or 422 FIELD_UNKNOWN; injection strings (`' OR 1=1 --`, `{"$ne": null}`, `; rm -rf /`) are stored or echoed as plain text; oversized body → 413; rate limit → 429 with `Retry-After`; no secrets or internals in errors |
| STATE | each valid transition; each invalid transition → a specific code, state unchanged |
| CONC | `asyncio.gather` of two identical creates → exactly one 201 and one 409; the same idempotency key twice → the same response and one effect; a stale `If-Match`/version → 409/412 |
| DATA | after create, update or delete, verify the row in the DB (`session` fixture), including timestamps and defaults |
| PERF | no N+1: count the SQL statements per request; list endpoints are always paginated (see `fk-test-db`) |

## Patterns

```python
@pytest.mark.parametrize(
    ("payload", "field", "code"),
    [
        pytest.param({}, "body.name", "FIELD_REQUIRED", id="VAL-01"),
        pytest.param({"name": "x" * 121}, "body.name", "TEXT_TOO_LONG", id="BV-06"),
        pytest.param({"name": "ok", "role": "admin"}, "body.role", "FIELD_UNKNOWN", id="SEC-01"),
    ],
)
async def test_should_reject_with_field_code_when_payload_is_invalid(
    self, client, count_rows, payload, field, code
) -> None:
    response = await client.post(URL, json=payload)
    assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY
    assert response.headers["content-type"].startswith("application/problem+json")
    error = response.json()["errors"][0]
    assert (error["field"], error["code"]) == (field, code)
    assert await count_rows() == 0                     # nothing persisted
```

```python
async def test_should_hide_other_users_order_when_ids_are_guessed(self, client_for, make_order):
    owner, intruder = client_for("alice"), client_for("bob")     # BOLA (AUTH-03)
    order = await make_order(owner)
    url = f"{URL}/{order['id']}"
    assert (await intruder.get(url)).status_code == HTTPStatus.NOT_FOUND
    assert (await intruder.patch(url, json={"note": "x"})).status_code == HTTPStatus.NOT_FOUND
    assert (await intruder.delete(url)).status_code == HTTPStatus.NOT_FOUND
    assert (await owner.get(url)).json() == order                              # unchanged
```

```python
async def test_should_create_once_when_requests_race(self, client):              # CONC-01
    first, second = await asyncio.gather(*(client.post(URL, json={"name": "Race"}) for _ in range(2)))
    assert sorted([first.status_code, second.status_code]) == [HTTPStatus.CREATED, HTTPStatus.CONFLICT]
```

```python
async def test_should_return_service_unavailable_when_payment_gateway_times_out(self, client, respx_mock):
    respx_mock.post(GATEWAY_URL).mock(side_effect=httpx.ReadTimeout("slow"))     # ERR-05
    response = await client.post(PAY_URL, json=VALID_PAYMENT)
    assert (response.status_code, response.json()["code"]) == (HTTPStatus.SERVICE_UNAVAILABLE, "PAYMENT_GATEWAY_UNAVAILABLE")
```

Messages: for each error code, assert `detail` for every supported language, using
`Accept-Language: en` and `vi`. In `backend/`, a catalogue test already checks that every
registered error has every language; API tests check that the right one is returned.

## Contract and fuzz tests

- **Schema:** validate the response against the OpenAPI schema (`schemathesis`, or
  `openapi-core`) in the HP tests, and check that the error responses for each route are
  documented.
- **Fuzz:** Schemathesis generates inputs from OpenAPI. It must find no 5xx response and
  no response that does not match the schema. Stateful mode chains create → get → update
  → delete through OpenAPI links.
  ```bash
  uvx schemathesis run http://localhost:8000/openapi.json --checks all --max-examples 50
  ```
  - Run it against a throwaway database: it creates, changes and deletes records.
  - `ST101` (server error), `ST103` (undocumented status) and `ST105` (undocumented content
    type) are defects. Fix the code or the contract.
  - `ST202` (schema-valid request rejected) is a defect when the schema could state the rule
    (null, length, range) and is expected for a business rule it cannot. Read it before you
    dismiss it.
  - Each defect it finds becomes a REG case with a fixed example.
- **Consumer contracts** between services: Pact or a shared schema test. Keep it in
  `tests/contract/`.

## OWASP API Security Top 10 (2023): checks per API

| Risk | Test |
|---|---|
| API1 BOLA | another user's id on every `/{id}` route → 404/403 |
| API2 Broken authentication | missing, malformed, expired or wrong-signature token; login brute force is limited |
| API3 BOPLA | the response has no hidden fields; writing a read-only or privileged field is rejected or ignored |
| API4 Resource consumption | page size is capped; body size limit; rate limit; slow queries are bounded by a timeout |
| API5 BFLA | each admin route called with a user role → 403 |
| API6 Sensitive business flows | abuse via automation (bulk buy, coupon replay) is limited |
| API7 SSRF | URL inputs cannot reach internal hosts or metadata IPs |
| API8 Misconfiguration | no debug docs in production; CORS is not `*` with credentials; security headers set; errors leak nothing |
| API9 Inventory | no undocumented or old routes respond (compare routes with OpenAPI) |
| API10 Unsafe consumption | third-party responses are validated; their failures are handled (ERR cases) |

## Run and report

```bash
uv run pytest tests/api -q                       # api level (needs the test DB)
uv run pytest -k "BOLA or AUTH" -q               # by id or keyword
uv run pytest --co -q | wc -l                    # count collected cases
```

Fill in the *Results* section of the TC doc (command, passed, failed, skipped). Every
failure is either a bug (open it, then add a REG case) or a wrong expectation (fix the TC
doc first, and say why).
