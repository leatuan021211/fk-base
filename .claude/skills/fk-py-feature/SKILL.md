---
name: fk-py-feature
description: Implement a backend feature in an fk-py-scaffold FastAPI project. It generates a complete slice (SQLAlchemy model, Pydantic schemas, per-error classes, repository Protocol and implementation, service class, composition root, router, unit and API tests) and registers it. It then adapts the slice to the TS and DB docs (fields, business rules, queries, errors), writes and reviews the Alembic migration, and passes the quality gates. Use when a TASK, TS or user request asks for a new resource, endpoint, entity, table or use case in the Python backend.
---

# fk-py-feature

## 1. Generate the slice

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-py-feature" ] && PYK="$b" && break; done
python3 "$PYK/fk-py-feature/scripts/new_feature.py" order_item --plural order_items --en "order item" --vi "mục đơn hàng"
```

It writes `src/app/features/<entity>/` and its tests, and adds the router and model
imports at the `[fk-py-feature]` markers. The output is a working CRUD slice on a
unique `name`, with 100% branch coverage. It is a starting point: reshape it to the spec.

## 2. Adapt to the spec (inside out)

Work in this order. Each step keeps the tests green.

1. **constants.py:** every limit, path, field name and constraint name the slice uses.
2. **models.py:** columns from the DB doc.
   - Name constraints through the naming convention: `uq_<table>_<column>`,
     `fk_<table>_<column>_<ref>`, `ck_<table>_<name>`.
   - Add an index only for a query the TS needs.
   - Use `Numeric` for money, never float.
   - Use `DateTime(timezone=True)`.
3. **errors.py:** one class per failure the TS lists (see `fk-py-errors`).
   - Register each unique, foreign-key and check constraint with
     `constraint_errors.register(...)`.
4. **schemas.py:**
   - `Create` and `Update` use `extra="forbid"`.
   - Use `Annotated` constraints (`StringConstraints`, `Field(gt=...)`) with the
     constants.
   - `Update` fields are optional and pass through `reject_null`.
   - `Read` uses `from_attributes=True`.
   - Custom rules raise `PydanticCustomError(type, ...)` with a registered field rule.
5. **repository.py:**
   - Add the queries the service needs to the **Protocol first**, then implement them.
   - Use SQLAlchemy 2 `select()` and always bind parameters.
   - Load relationships with `selectinload`; never lazy-load in async code.
6. **service.py:** one method per use case.
   - Order inside a method: validate business rules → raise the specific AppError →
     mutate → `repository.save/add` → `transaction.commit()`.
   - The service never catches errors to hide them.
7. **router.py:**
   - Thin.
   - `status_code=HTTPStatus.X`.
   - `responses=error_responses(<every AppError the route can raise>)`, with
     `MalformedBodyError` on every route that takes a body.
   - The return type is the `Read` schema.
8. **dependencies.py:** wire any new collaborators. Other feature services are injected
   here, never imported into the repository.

## 3. Migration

```bash
uv run alembic revision --autogenerate -m "create order_items"
```

Review every revision before it is committed:
- [ ] the constraint names match `constants.py`;
- [ ] `server_default`s and nullability are as intended;
- [ ] the indexes are the ones the TS needs;
- [ ] `downgrade()` truly reverses `upgrade()`; the test session runs upgrade → tests →
      downgrade;
- [ ] data changes run as a separate step;
- [ ] a NOT NULL column on a filled table gets a default or a backfill first
      (expand → migrate → contract);
- [ ] nothing is renamed in place on a live table without a two-step plan.

## 4. Tests and gates

Follow `fk-py-testing`: update the generated tests for every rule, field and error you
added. Then run, in order, until all are clean:

```bash
uv run ruff check --fix . && uv run ruff format . && uv run mypy
python3 "$PYK/fk-py-quality/scripts/pyguard.py" .
uv run pytest            # fails under 90% branch coverage
```
