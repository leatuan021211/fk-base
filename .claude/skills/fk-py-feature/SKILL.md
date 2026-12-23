---
name: fk-py-feature
description: Implement a backend feature in an fk-py-scaffold FastAPI project by generating a complete slice (model, schemas, errors, repository, service, router, unit and API tests), adapting it to the TS and DB docs, writing the Alembic migration and passing the gates. Use when a TASK, TS or user request asks for a new resource, endpoint, entity, table or use case in the Python backend.
---

# fk-py-feature

## 1. Generate the slice

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/new_feature.py" order_item --plural order_items --en "order item" --vi "mục đơn hàng"
```

It writes `src/app/features/<entity>/` and its tests, and registers the router and model at the
`[fk-py-feature]` markers. The result is a working CRUD slice on a unique `name`. Reshape it to the
spec.

## 2. Adapt it, inside out

Keep the tests green after each step.

1. **constants.py**: every limit, path, field and constraint name.
2. **models.py**: columns from the DB doc. Constraint names follow the convention
   (`uq_<table>_<column>`, `fk_<table>_<column>_<ref>`, `ck_<table>_<name>`). `Numeric` for money,
   `DateTime(timezone=True)`, an index only for a query the TS needs.
3. **errors.py**: one class per failure in the TS, and `constraint_errors.register(...)` for each
   constraint a user can trigger (`fk-py-errors`).
4. **schemas.py**: `Create` and `Update` use `extra="forbid"` and `Annotated` limits from the
   constants. `Update` fields are optional and pass through `reject_null`.
5. **repository.py**: add the query to the **Protocol first**, then implement it. Load
   relationships with `selectinload`; lazy loading fails in async code.
6. **service.py**: one method per use case: check rules → raise the specific AppError → mutate →
   `repository.save/add` → `transaction.commit()`.
7. **router.py**: thin; `responses=error_responses(<every AppError the route can raise>)`, with
   `MalformedBodyError` on every route that takes a body.
8. **dependencies.py**: wire new collaborators. Another feature's service is injected here, never
   imported into the repository.

## 3. Migration

```bash
uv run alembic revision --autogenerate -m "create order_items"
```

Autogenerate is a draft. Check the constraint names against `constants.py`, the `server_default`s
and nullability, and that `downgrade()` truly reverses `upgrade()`. Data changes run as a separate
step. A NOT NULL column or a rename on a filled table needs expand → migrate → contract.

## 4. Tests and gates

Extend the generated tests for every rule, field and error you added (`fk-py-testing`), then run
the gates in `fk-py-quality` until all are clean.
