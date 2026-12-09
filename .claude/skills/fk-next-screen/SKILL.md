---
name: fk-next-screen
description: Build Next.js screens from the approved REQ, UI and WF docs in an fk-next-scaffold project. It analyses the wireframe into routes, regions, components, data, actions, states and copy; generates a CRUD screen set for a backend resource (list with pagination and empty state, create, edit, delete with confirmation) wired to the typed DAL and Server Actions; adapts it to the wireframe; and records every deviation from the wireframe as a change request. Use when a TASK asks for a page, screen, form or flow in the frontend, or when turning a wireframe into code.
---

# fk-next-screen

Work order:
1. analyse the docs (screen brief);
2. generate the screen set;
3. adapt it to the wireframe;
4. log deviations as change requests;
5. pass the gates.

## 1. Screen brief (analysis before code)

Read the TASK and its links: REQ (ACs, rules, roles), UI (screens, states, copy,
validation), WF (layout, numbered annotations), DS (tokens), TS (endpoints, error codes)
and FLOW (paths). For each screen, write a brief in the TASK or a scratch note:

| Item | From | Becomes |
|---|---|---|
| route and URL state (page, filters, tab) | UI navigation, WF | `src/app/<route>/page.tsx`; search params, never client-only state, for anything shareable |
| regions and components | WF frames and annotations | components under `features/<x>/components/`; reuse `components/ui` |
| data per region | UI data bindings, TS | DAL functions (server-only), typed from `schema.d.ts` |
| actions | UI actions, FLOW | Server Actions plus `useActionState`; one per mutation |
| states | UI states | `loading.tsx` (sized skeleton), EmptyState, inline Alert, error.tsx, not-found, success status |
| validation and errors | UI validation, TS error list | rely on backend codes; map business codes to fields (`FIELD_FOR_CODE`) |
| copy | UI copy (EN/VI) | `messages/en.json` and `vi.json` keys; never literals |
| access | REQ roles | the proxy prefix (optimistic) **and** a guard inside each action or DAL call |
| a11y and responsive | UI a11y, WF breakpoints | landmarks, headings, labels, focus management, 360/768/1440 px |

Anything missing or contradictory (a state without copy, an error without a message, a WF
that disagrees with the UI doc) is a question for the user: return NEEDS_INPUT with a
recommendation. Never invent behaviour.

## 2. Generate the screen set

The backend resource must exist first (`fk-py-feature`). Then refresh the types and generate:

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-next-screen" ] && NXK="$b" && break; done
npm run api:types
python3 "$NXK/fk-next-screen/scripts/new_screen.py" order_item --en "order item" --en-plural "order items" --vi "mục đơn hàng"
npm run check
```

It writes the following and adds the nav item:
- `src/features/<entity>/`: constants, dal, actions, form, table, delete form;
- `src/app/<entities>/`: list, `new`, `[id]/edit`, loading;
- EN/VI messages;
- unit tests;
- an e2e journey.

Already in the generated set:
- the error summary takes focus;
- a 409 business error appears on its field;
- the input survives an error;
- submit is disabled while pending;
- delete asks for confirmation and each delete button has a full name ("Delete Tea");
- the list has an empty state, keeps the page in the URL, and shows a success status after
  a redirect;
- an unknown id gives the 404 page;
- an API failure shows a localised alert with a trace reference.

## 3. Adapt to the wireframe

Change the generated code to match the WF and UI docs:
- **Fields:** add each field in the order backend schema → `constants.ts` (limits mirror the
  backend constants) → form `Field`s → table columns → messages.
- **Layout:** structure follows the WF regions, using semantic landmarks. Styling uses
  tokens from the DS doc only (`fk-design-tokens`); no ad-hoc colours or sizes.
- **Interactions** the WF annotates: inline edit, filters (as URL params), bulk actions,
  dialogs (focus trap and return).
- Remove what the WF does not include, for example delete from the list.
- Keep each file focused: a component over about 150 lines, or one with more than one
  responsibility, gets split.

## 4. Deviations become change requests

When the implementation cannot or should not follow the approved WF or UI exactly
(technical limit, a11y conflict, better UX found, backend constraint), **do not silently
diverge**:

```bash
python3 "$NXK/fk-change-request/scripts/cr.py" add --source implementation --affects "WF-002,UI-002" \
  --title "Cards instead of table below 640px" --title-vi "Dùng thẻ thay bảng dưới 640px" \
  --why "Table needs horizontal scroll at 360px" --why-vi "Bảng phải cuộn ngang ở 360px"
```

Then:
- Ask the user, with your recommendation.
- Build the approved version.
- If the user accepts, update the docs (`fk-changelog`), then mark the request with
  `cr.py implemented`.
- If the user rejects, the record stays, with its reason.

## 5. Gates

- `npm run check`: lint with 0 warnings, Prettier format check, typecheck, unit tests with ≥ 90% coverage, and dependency rules. The generator formats the files it writes with the project's Prettier (after `npm install`; before it, run `npm run format`).
- `nextguard.py`: 0 findings.
- `npm run build`.
- `E2E_BACKEND=1 npm run e2e`, with the backend running. Cover the journeys and the axe
  scans of each state.
- Compare against the WF side by side at 360, 768 and 1440 px. Each difference is fixed or
  becomes a CR.
