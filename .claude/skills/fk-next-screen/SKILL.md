---
name: fk-next-screen
description: Build Next.js screens from the approved REQ, UI and WF docs in an fk-next-scaffold project by analysing the HTML design or wireframe, generating a CRUD screen set wired to the typed DAL and Server Actions, adapting it, and logging every deviation as a change request. Use when a TASK asks for a page, screen, form or flow in the frontend, or when turning a design or wireframe into code.
---

# fk-next-screen

## 1. Screen brief, before code

Read the TASK and its REQ, UI, WF, DS, TS and FLOW docs. For each screen note:

| Item | Becomes |
|---|---|
| route and shareable state (page, filters, tab) | `src/app/<route>/page.tsx` and search params, never client-only state |
| regions | components in `features/<x>/components/`, reusing `components/ui` |
| data per region | DAL functions typed from `schema.d.ts` |
| actions | one Server Action per mutation, with `useActionState` |
| states | `loading.tsx`, EmptyState, inline Alert, `error.tsx`, not-found, success status |
| validation and errors | backend codes; business codes map to fields in `FIELD_FOR_CODE` |
| copy | keys in `messages/en.json` and `vi.json` |
| access | the proxy prefix **and** a guard inside each action or DAL call |

A state without copy, an error without a message, or a WF that disagrees with the UI doc is a
question for the user: return it with a recommendation. Never invent behaviour.

## 2. Generate

The backend resource must exist first (`fk-py-feature`).

```bash
npm run api:types
python3 "${CLAUDE_SKILL_DIR}/scripts/new_screen.py" order_item --en "order item" --en-plural "order items" --vi "mục đơn hàng"
npm run check
```

You get list, create, edit and delete with their states, focus handling, error mapping, EN/VI
messages, unit tests, an e2e journey and the nav item.

## 3. Adapt to the design

- Add a field in this order: backend schema → `constants.ts` (same limits as the backend) → form
  `Field` → table column → messages.
- Structure, states and look follow the UI doc's HTML design (the WF when there is none); styling uses
  DS tokens only (`fk-design-tokens`).
- Filters are URL params. Remove what the design does not include.
- Split a component past about 150 lines or with a second responsibility.

## 4. Deviations become change requests

When you cannot or should not follow the approved WF or UI doc, **do not silently diverge**:

```bash
python3 "${CLAUDE_SKILL_DIR}/../fk-change-request/scripts/cr.py" add --source implementation --affects "WF-002,UI-002" \
  --title "Cards instead of table below 640px" --title-vi "Dùng thẻ thay bảng dưới 640px" \
  --why "Table needs horizontal scroll at 360px" --why-vi "Bảng phải cuộn ngang ở 360px"
```

Ask the user with your recommendation, and build the approved version meanwhile. What follows each
decision is in `fk-change-request`.

## 5. Gates

`npm run check`, `nextguard.py` with 0 findings (`fk-next-security`), `npm run build`, and
`E2E_BACKEND=1 npm run e2e` with the backend running. The generator formats what it writes with the
project's Prettier; before `npm install`, run `npm run format` afterwards. Then compare with the
HTML design (`fk-test-ui`, *Look at the running app*): each difference is fixed or becomes a CR.
