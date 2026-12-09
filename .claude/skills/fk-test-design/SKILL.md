---
name: fk-test-design
description: Analyse a feature and design its test cases. It reads the REQ, TS, DB, FLOW and UI docs and derives test conditions, then classifies every case (happy, alternative, validation, boundary, edge, business rule, error, auth, security, state, concurrency, data integrity, performance, accessibility, compatibility, regression) using ISTQB techniques (equivalence partitioning, boundary values, decision tables, state transitions, pairwise, error guessing). It writes a TC catalogue in specs/quality/ that traces each case to an AC and to the test that automates it, and checks coverage with a script. Use when a feature or REQ needs test cases, when asked what to test or which cases are missing, before writing API, UI or DB tests, or when verifying that a feature is fully tested.
---

# fk-test-design

**Goal:** the smallest set of cases that would catch the likely bugs, each traceable to a
requirement and to the code that runs it.

The flow is analyse → condition → technique → case → level → automate → verify.

Follow the `fk-workspace` conventions. Case categories are listed in
[references/categories.md](references/categories.md), and techniques with worked
examples in [references/techniques.md](references/techniques.md).

## 1. Analyse (test basis)

Read the linked documents and extract **test conditions**: things that can be true or
false about the feature.

| Source | Extract |
|---|---|
| REQ | every AC (Given/When/Then), FR, NFR, business rule, actor, permission |
| TS | each endpoint or interface: inputs with type, limits and format; outputs; the **error list** (codes, statuses); idempotency; rate limits |
| DB | constraints (unique, FK, check, not null), cascades, defaults, indexes, migrations |
| FLOW | main, alternative and error paths; state diagram (states, events, guards) |
| UI | screens, fields, states (empty, loading, error, partial, success), validation, copy, a11y, responsive |

Gaps are findings. A field without limits, a rule without an outcome, or an error with no
message is ambiguous. Write each one as `TBD(...)` in the TC doc and return it as a
question. Never guess expected results.

## 2. Pick techniques per condition

| Condition shape | Technique | Gives |
|---|---|---|
| input with classes (type, format, enum) | equivalence partitioning | one case per valid class, one per invalid class |
| ordered input (number, length, date, count, page) | boundary value analysis | min-1, min, max, max+1 (3-value adds min+1, max-1) |
| several conditions decide one outcome | decision table | one case per rule column |
| entity lifecycle or workflow | state transition | every valid transition once (0-switch), plus the invalid-transition matrix |
| many independent options (browser × locale × role) | pairwise | every pair covered with far fewer cases |
| known failure modes | error guessing | null, empty, duplicate, concurrent, timeout, huge, unicode, injection |
| end-to-end goal | use case / scenario | the main path plus each alternative path |

Generate the field-level partitions and boundaries instead of writing them by hand:

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-test-design" ] && TD="$b/fk-test-design" && break; done
python3 "$TD/scripts/boundaries.py" "name:str[1..120]" "qty:int[1..100]" "price:decimal[0.01..9999.99]" \
  "status:enum[draft,paid,cancelled]" "email:email" "due:date[2026-01-01..2026-12-31]" "tags:list[0..10]?" --three
```

## 3. Write cases (TC doc)

Copy [template.md](template.md) to `specs/quality/TC-xxx-<slug>.md` and its `.vi.md`
twin. Set `links:` to the REQ, the EVAL and the design docs used.

Each row has:
- **ID** = `<CAT>-NN`, for example `BV-03`.
- **AC**: the AC or rule it proves.
- **Technique**.
- **Level**: unit, api, db, ui, e2e or manual.
- **Preconditions or data**.
- **Input or steps**.
- **Expected**: the observable result. For an error this is the status, `code` and
  message; for data it is what is persisted or not persisted.
- **Priority** (P1-P3).
- **Automated in**: `path::Class::test_name`, or `manual`.

Rules:
- Every AC has at least one **HP** case and at least one negative case (VAL, BV, RULE,
  ERR or AUTH).
- Every error code in the TS has a case. Every DB constraint a user can trigger has a
  case at DB or API level.
- Every input with limits has BV cases on **both** sides of **each** limit.
- One behaviour per case. Expected results are concrete values, never "works" or "shows
  an error".
- Put each case at the **lowest level** that can prove it:
  - rules and validation: unit;
  - contracts, error codes and auth: api;
  - constraints and migrations: db;
  - real user journeys and a11y: ui/e2e.
  E2E covers the happy path of each journey plus the few critical errors, not every
  boundary.
- **Priority:**
  - P1 is money, data loss, security, or the main journey.
  - P2 is common errors.
  - P3 is rare edges.
  - Cut from P3 first when time is short, and say so in the doc.

## 4. Check coverage

```bash
python3 "$TD/scripts/tccheck.py" specs/quality/TC-001-orders.md          # finds the REQ via links
python3 "$TD/scripts/tccheck.py" specs/quality/TC-001-orders.md --tests backend/tests   # also checks Automated-in targets exist
```

The script reports:
- the AC × category matrix;
- ACs with no case;
- ACs without both a happy and a negative case;
- unknown categories and duplicate IDs;
- missing expected results;
- the manual and automated share;
- with `--tests`, `Automated in` references that point at no existing test.

Paste its summary into the doc's *Coverage* section.

## 5. Automate and run

Write the automated cases with the guide for each layer, keeping one test per case and
naming it after the expectation:

| Level | Guide |
|---|---|
| api | `fk-test-api` |
| ui, e2e, a11y | `fk-test-ui` |
| db, migrations | `fk-test-db` |
| Python backend unit | `fk-py-testing` |

Then run the suite and fill in the result status. A new bug found while testing gets:
- a failing test first;
- the fix;
- a row in the TC doc as a REG case.

## 6. Verify (before reporting done)

Use `fk-verify`. For each AC, cite:
- the cases;
- the test command;
- the observed pass output.

A case counts as passed only if it was **run in this session** and the run was read.
Check that a test can fail: break the code or the data on purpose once for each new P1
case, watch the test go red, then restore. Report:
- the coverage matrix;
- pass, fail and skip counts;
- the remaining manual cases;
- open TBDs;
- risks not covered.

## Completion criterion

- Every AC and every TS error code is mapped to a case.
- `tccheck.py` reports no gaps, or each gap is listed as an accepted risk.
- Every P1 case is automated and passing.
- `check.py specs` reports 0 errors.
