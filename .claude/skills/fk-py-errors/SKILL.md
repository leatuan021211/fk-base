---
name: fk-py-errors
description: Design and implement complete error handling for the fk-py-scaffold FastAPI backend. Every failure gets its own AppError subclass with a unique code, an HTTP status, and messages in every language. The skill covers field-level validation codes, mapping database constraints and SQLSTATEs to specific errors, the RFC 9457 problem+json response, OpenAPI error docs, and a failure-mode checklist per endpoint. Use when adding or changing an endpoint or business rule, when an error returns a generic or wrong message, or when asked to cover all errors.
---

# fk-py-errors

**Rule:** one failure = one class = one `code` = one message per language. The client
branches on `code`; people read `detail`. Never raise `HTTPException`, a builtin
exception, or a bare string.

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
| `BadRequestError` | 400 | a request that cannot be understood (rare: Pydantic covers most) |
| `AuthenticationError` | 401 | missing or invalid credentials |
| `PermissionDeniedError` | 403 | authenticated but not allowed |
| `NotFoundError` | 404 | the target resource does not exist |
| `ConflictError` | 409 | duplicates, stale versions, the resource is in use |
| `BusinessRuleError` | 422 | the request is valid but a domain rule forbids it |
| `ServiceUnavailableError` | 503 | a dependency is down, busy or timed out |
| `InternalError` | 500 | a bug or unknown failure; logged with the trace id |

A subclass may override `status` (for example 504) or add `details`.
`AppError.__init_subclass__` rejects a missing `code` or `messages`, and a duplicate
code, at import time.

## Field errors

Pydantic error types map to codes in `app/errors/validation.py`: `FIELD_REQUIRED`,
`TEXT_TOO_LONG`, `NUMBER_BELOW_MINIMUM`, `NOT_A_UUID`, `INVALID_CHOICE` and others.
Each field error carries its own `field`, `code` and `message` inside `errors[]`.

For a custom rule:

```python
OVERLAPPING_PERIOD = "overlapping_period"
register_field_rule(OVERLAPPING_PERIOD, FieldRule("PERIOD_OVERLAPS", translations(
    en="Ends before it starts.", vi="Thời điểm kết thúc sớm hơn bắt đầu.")))
# in a validator:
raise PydanticCustomError(OVERLAPPING_PERIOD, "ends before start")
```

## Database errors

The repository flush and the transaction commit translate driver errors through
`translate_db_error`:
1. a **registered constraint name** gives its feature error;
2. otherwise the **SQLSTATE** gives a generic error: 23505 duplicate, 23503 missing
   reference or in use, 23502 missing value, 23514 check, 22001 too long, 22003 out of
   range, 22021 a character PostgreSQL cannot store (NUL), 40001/40P01 concurrent update, 57014 timeout, class 08 unavailable;
3. anything else gives `DATABASE_ERROR` (500).

Register every unique, foreign-key and check constraint a user can trigger, so that a
race that passes the service pre-check still returns the precise code.

## Coverage checklist (per endpoint)

Write the failure modes in the TS. Each one has an error class, a row in `responses=`
and a test. A route with a body lists `MalformedBodyError` too. `ContractFastAPI`
(`app/api/openapi.py`) documents these rows as `application/problem+json`, the type the
handlers send.

- **Input:** malformed body; each field (missing, wrong type, too short or long, out of
  range, bad format, unknown field, null where not allowed); invalid path id; invalid
  paging.
- **Existence:** the target is missing; a referenced id is missing.
- **State and rules:** duplicate; wrong state (already paid, archived); a limit is
  exceeded; an ordering or time rule; ownership or permission.
- **Concurrency:** a duplicate created at the same moment, which the constraint
  registry catches; a stale update.
- **Infrastructure:** database down, busy or timed out; an external service fails (add
  a `ServiceUnavailableError` subclass per dependency); anything unexpected → 500 with a
  trace id and no internals in the body.

`tests/unit/errors/test_errors.py` checks with subtests that every registered error and
field rule has every language, consistent placeholders and a valid code format.
