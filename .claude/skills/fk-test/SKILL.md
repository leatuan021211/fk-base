---
name: fk-test
description: "Work out which cases a feature needs, then automate them: API, UI and end-to-end in a browser, database, migrations and races. Use to ask what to test or what is not covered, to write those tests, or to look at the running app."
---

# fk-test

This page designs the cases. The guides automate them.

## Guides

Read only the guide you need. In a guide, `<fk-test>` stands for this folder: `${CLAUDE_SKILL_DIR}`.

| Work | Guide |
|---|---|
| API tests: contract, errors, permissions, fuzzing | [api/guide.md](api/guide.md) |
| Playwright and component tests; look at the running app | [ui/guide.md](ui/guide.md) |
| Migrations, constraints, transactions, races | [database/guide.md](database/guide.md) |

Backend unit tests and the coverage gate: `fk-backend/testing`.

**Goal:** the smallest set of cases that would catch the likely bugs, each traceable to a
requirement and to the test that runs it. Document rules: `fk-workspace`.

## 1. Extract test conditions

From the REQ take every AC, rule, role and NFR; from the TS each input with its limits and the
**error list**; from the DB constraints and cascades; from the FLOW states and invalid
transitions; from the UI doc states, validation and copy.

A field without limits, a rule without an outcome or an error without a message is a finding:
write `TBD(...)` and return it as a question. Never guess an expected result.

## 2. Pick a technique

| Condition | Technique |
|---|---|
| classes of input (type, format, enum) | equivalence partitioning: one case per class |
| ordered input (number, length, date, count, page) | boundary values: min-1, min, max, max+1 |
| several conditions, one outcome | decision table: one case per rule column |
| lifecycle | every valid transition once, plus the invalid ones |
| many independent options | pairwise |
| known failure modes | error guessing: duplicate, concurrent, timeout, huge, injection |

Worked examples: [references/techniques.md](references/techniques.md). Generate the field cases:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/boundaries.py" "name:str[1..120]" "price:decimal[0.01..9999.99]" \
  "status:enum[draft,paid]" "email:email" "due:date[2026-01-01..2026-12-31]" "tags:list[0..10]?" --three
```

## 3. Write the TC doc

Copy [template.md](template.md) to `specs/quality/TC-xxx-<slug>.md` and its VI twin. IDs are
`<CAT>-NN`; the categories and the minimum set per AC are in
[references/categories.md](references/categories.md).

- One behaviour per case. Expected results are concrete values: status, `code`, message, and what
  is or is not stored.
- Put each case at the **lowest level** that proves it: rules in unit, contracts and auth in api,
  constraints and migrations in db, journeys and a11y in ui/e2e.
- **P1** money, data loss, security or the main journey; **P2** common errors; **P3** rare edges.
  Cut P3 first when time is short, and say so in the doc.

## 4. Check coverage

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/tccheck.py" specs/quality/TC-001-orders.md --tests backend/tests
```

It reports the AC × category matrix, ACs without a happy or a negative case, duplicate IDs,
missing expected results, and `Automated in` targets that do not exist. Paste the summary into
*Coverage*.

## 5. Automate, run, verify

Use `fk-test/api`, `fk-test/ui`, `fk-test/database`, and `fk-backend/testing` for backend unit tests: one test
per case. A bug found on the way gets a failing test first, then the fix, then a REG row.

Break the code or data on purpose once for each new P1 case and watch the test go red. A case
counts as passed only if you ran it in this session.

**Done when** every AC and every TS error code has a case, `tccheck.py` shows no gap (or the gap is
an accepted risk), and every P1 case is automated and passing. Report the matrix, the counts, the
manual cases left and the open TBDs.
