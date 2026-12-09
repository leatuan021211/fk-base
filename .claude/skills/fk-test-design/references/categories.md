# Test case categories

Every case has exactly one category: the reason it exists. Use the code as the ID prefix
(`BV-03`). The **Level** column gives the lowest level that usually proves the case.

| Code | Category | What it proves | Typical level | Examples |
|---|---|---|---|---|
| HP | Happy path | the main success scenario of an AC works with typical valid data | api, e2e | create an order with 2 items → 201, total correct, row persisted |
| ALT | Alternative path | other **valid** ways through the flow | api, ui | optional fields omitted or present; pay by card vs. wallet; guest vs. member |
| VAL | Validation | malformed or invalid input is rejected **before** any effect, with a field-level code | unit, api | missing required field, wrong type, bad email or format, unknown field, null where forbidden, invalid enum |
| BV | Boundary | behaviour exactly at and just past each limit | unit, api | length 0/1/120/121; qty 0/1/100/101; first and last page, page past the end; date at the start and end of a range |
| EDGE | Edge | unusual but **valid** input or state that code often mishandles | unit, api, db | empty list; Unicode with Vietnamese diacritics and emoji; leading or trailing spaces; case-only differences; timezone or DST change; Feb 29; very large result; zero amount; first record ever |
| RULE | Business rule | a domain rule rejects a valid-looking request with its specific error | unit, api | order already paid; stock insufficient; limit per user exceeded; end before start |
| ERR | Error handling | expected failures produce the right status, code and message and leave no partial effect | api, unit | not found; conflict or duplicate; dependency down or timeout → 503/504; DB unavailable; unexpected error → 500 with trace id and no internals |
| AUTH | Authentication and authorization | only the right actor reaches the right object, field and function | api, e2e | no token → 401; expired token; another user's object id → 404/403 (BOLA); regular user on an admin route (BFLA); writing a read-only field (BOPLA) |
| SEC | Security | the input cannot become code or exceed safe limits | api, ui | SQL, NoSQL or command injection payloads; XSS in rendered text; mass assignment of `role`/`price`; oversized body; rate limit; SSRF via a URL field; secrets not in responses or logs |
| STATE | State transition | valid transitions work; invalid ones are refused with a specific code | unit, api | draft→paid ok; cancelled→paid refused; double submit; resume after a refresh |
| CONC | Concurrency and idempotency | simultaneous or repeated requests stay correct | api, db | two creates with the same unique name → one 201, one 409; retrying with the same idempotency key → the same result; lost-update check |
| DATA | Data integrity and persistence | what is stored, cascaded, rolled back, migrated | db, api | FK prevents an orphan; cascade delete; rollback after a mid-way failure leaves nothing; defaults and timestamps; migration up/down keeps data |
| PERF | Performance | an NFR threshold under a defined load | load | p95 < 300 ms at 50 rps; list with 10k rows stays paginated; no N+1 queries |
| A11Y | Accessibility | WCAG 2.1 AA for the screen | ui | axe scan has no violations; keyboard-only flow; focus order and visible focus; labels; contrast; screen-reader names |
| COMPAT | Compatibility and i18n | supported browsers, viewports, locales | ui, e2e | Chromium, Firefox, WebKit; 360 px and 1440 px; EN and VI copy fits; date, number and currency formats |
| REG | Regression | a fixed bug stays fixed; neighbouring behaviour still works | any | the test written for bug #123; existing endpoints unchanged after a new feature |

## Minimum set per AC

- **≥ 1 HP**, and **≥ 1 negative** (VAL, BV, RULE, ERR or AUTH).
- One **BV** pair on each side of each limit the AC touches.
- One **AUTH** case if the AC involves an owned object or a role.
- One **CONC** case if the AC creates something unique or moves money or stock.
- One **STATE** invalid-transition case if the entity has a lifecycle.
- One **ERR** case per error code that the TS lists for the endpoint.

## Negative vs. edge vs. boundary

- **Boundary**: values at the **edges of a partition** of an ordered input. Both sides
  are tested: one is accepted, the next is rejected.
- **Edge**: **valid** but unusual input or state. It must be accepted and handled
  correctly.
- **Validation and negative**: **invalid** input that must be rejected with a specific
  code and no side effect.
- A boundary case that fails (max+1) is still categorised **BV**, not VAL. That keeps the
  limits visible in the matrix.

## Expected result checklist

**API:**
- status;
- `code`;
- message in each language;
- `errors[].field`;
- headers (`Location`, `Content-Language`, `X-Request-ID`);
- the response body schema.

**Data:**
- the row exists or does not exist;
- the values stored (normalised, for example trimmed);
- counts unchanged after a failure.

**UI:**
- what is visible (text, role, state);
- focus;
- the URL;
- the toast or inline error;
- what is **not** shown (no stack trace, no double submit).

**Side effects:**
- an email, event or job was sent once, or not at all on failure;
- the audit log entry.
