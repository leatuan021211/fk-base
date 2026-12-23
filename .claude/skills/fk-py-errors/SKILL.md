---
name: fk-py-errors
description: Design and implement error handling for the fk-py-scaffold FastAPI backend, where every failure has its own AppError subclass, unique code, HTTP status and EN/VI message, with field validation codes, database constraint and SQLSTATE mapping, RFC 9457 problem+json and OpenAPI error docs. Use when adding or changing an endpoint or business rule, when an error returns a generic or wrong message, or when asked to cover all errors.
---

# fk-py-errors

**Rule:** one failure = one class = one `code` = one message per language. The client branches on
`code`; people read `detail`. Never raise `HTTPException`, a builtin exception or a bare string.

## Add an error

```python
# src/app/features/order/errors.py
class OrderAlreadyPaidError(BusinessRuleError):          # category sets the HTTP status
    code = "ORDER_ALREADY_PAID"                            # UPPER_SNAKE, globally unique
    messages = translations(                               # every Language is required
        en="Order {order_id} is already paid.",
        vi="Đơn hàng {order_id} đã được thanh toán.",
    )

raise OrderAlreadyPaidError(order_id=order.id)             # params fill the placeholders
```

| Category | Status | Use for |
|---|---|---|
| `BadRequestError` | 400 | a request that cannot be understood (rare) |
| `AuthenticationError` / `PermissionDeniedError` | 401 / 403 | no valid credentials / not allowed |
| `NotFoundError` | 404 | the target resource does not exist |
| `ConflictError` | 409 | duplicate, stale version, resource in use |
| `BusinessRuleError` | 422 | a valid request that a domain rule forbids |
| `ServiceUnavailableError` | 503 | a dependency is down, busy or timed out; one subclass per dependency |
| `InternalError` | 500 | a bug; logged with the trace id |

A subclass may override `status` or add `details`. A missing `code` or `messages`, or a duplicate
code, fails at import time.

## Field errors

Pydantic error types map to codes in `app/errors/validation.py` (`FIELD_REQUIRED`, `TEXT_TOO_LONG`,
`NOT_A_UUID`…). For a custom rule:

```python
OVERLAPPING_PERIOD = "overlapping_period"
register_field_rule(OVERLAPPING_PERIOD, FieldRule("PERIOD_OVERLAPS", translations(
    en="Ends before it starts.", vi="Thời điểm kết thúc sớm hơn bắt đầu.")))
# in a validator:
raise PydanticCustomError(OVERLAPPING_PERIOD, "ends before start")
```

## Database errors

`translate_db_error` runs on flush and commit: a **registered constraint name** gives its feature
error; otherwise the **SQLSTATE** gives a generic one (23505 duplicate, 23503 reference, 23502 null,
23514 check, 22001 too long, 22003 out of range, 22021 a character PostgreSQL cannot store (NUL),
40001/40P01 concurrent update, 57014 timeout, class 08 unavailable); anything else is
`DATABASE_ERROR` (500).

Register every unique, foreign-key and check constraint a user can trigger. A race that passes the
service pre-check then still returns the precise code.

## Coverage per endpoint

Each failure mode in the TS has an error class, a row in `responses=` and a test. A route with a
body also lists `MalformedBodyError`. `ContractFastAPI` (`app/api/openapi.py`) documents these rows
as `application/problem+json`, the type the handlers send.

Walk this list: malformed body · each field · path id · paging · missing target · missing
reference · duplicate · wrong state · limit exceeded · ownership · simultaneous duplicate · stale
update · database down, busy or timed out · external service down · anything unexpected.

`tests/unit/errors/test_errors.py` checks languages, placeholders and code format for every
registered error.
