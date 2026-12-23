---
name: fk-next-api
description: "Integrate a Next.js App Router frontend with the FastAPI backend safely: types generated from OpenAPI, a server-only data access layer, RFC 9457 error mapping, Server Actions, pagination, BFF login with httpOnly cookies. Use when a screen needs backend data or mutations, the backend contract changes, or authentication is wired."
---

# fk-next-api

## Contract sync

```bash
npm run api:types                      # backend /openapi.json -> src/lib/api/schema.d.ts
npm run typecheck                      # every DAL call that no longer matches the contract fails here
```

- Regenerate after **every** backend change to routes or schemas. Commit the generated
  file with the frontend change that uses it.
- In CI, generate from the backend commit being deployed, then `tsc`. A diff shows contract
  drift.
- Never hand-write response types. Use
  `components["schemas"]["ProductRead"]`.

## Data Access Layer (server-only)

- One `features/<x>/dal.ts` per resource, starting with `import "server-only"`. It is the only
  code that calls `getApi()`.
- **Pages and layouts** (Server Components) call DAL functions directly and stream slow
  parts with `<Suspense>`. Start independent calls together (`Promise.all`): avoid
  waterfalls.
- **Client components** never fetch the backend. They receive data as props, or call a
  Server Action.
- DAL functions return the **minimal DTO** the UI needs. Never pass raw objects containing
  fields the user may not see. The backend filters by role, and the DAL must not widen that.
- `getApi()` adds the following to every call: `Accept-Language` (the user's locale, so
  backend messages arrive translated), `x-request-id` (trace id), and
  `Authorization: Bearer <session>`.

## Errors: one mapping, every case

`callApi` turns a failed response into an `ApiError(problem)`, where `problem` has status,
`code`, `detail`, `traceId` and `errors[]`:

| Backend result | UI behaviour |
|---|---|
| 422 with `errors[]` (field codes) | `toErrorState` puts each field message under its field (`body.name` → `name`); the summary takes focus |
| 409, 422 business code (e.g. `PRODUCT_NAME_TAKEN`) | the summary shows `detail`; `FIELD_FOR_CODE` also places it on the field |
| 404 on read | `notFound()`, which renders the localised not-found page |
| 404 on mutate (already deleted) | an inline message; the list is refreshed |
| 401 | redirect to login with `next=` (a same-site path only); clear the session in a Server Action or Route Handler, never while a page renders |
| 403 | the forbidden message; hide controls the role cannot use (UX only; the backend enforces) |
| 503, 504 or network down (`API_UNAVAILABLE`) | an inline alert with retry; the input is kept |
| other 5xx | the alert shows `detail` and a reference (trace id), never raw JSON or stack traces |
| unexpected exception (a bug) | re-thrown to `error.tsx`, which is generic, with digest and retry |

Messages come from the backend in the user's language. The frontend only owns
`API_UNAVAILABLE` and `UNEXPECTED_RESPONSE` (in `messages/*.json` under `errors`).

## Mutations

```ts
"use server";
export async function createProductAction(_prev: FormState, formData: FormData): Promise<FormState> {
  // await requireUser();                       // when the feature needs a role (nextguard NG009)
  const values = readValues(formData, PRODUCT_FORM_FIELDS);
  try {
    await createProduct({ name: values.name ?? "" });
  } catch (error) {
    return toErrorState(error, values, PRODUCT_FIELD_FOR_CODE);   // expected errors -> form state
  }
  revalidatePath(PRODUCT_ROUTE);                                    // fresh list
  redirect(productStatusRoute("created"));                          // PRG: no double submit on refresh
}
```

- Every Server Action is a **public POST endpoint**:
  - authorise inside it;
  - validate its input (the backend validates again);
  - return only what the form needs.
- Call `redirect()` outside `try` (it throws by design).
- After a mutation use `revalidatePath(path)`, or `updateTag(tag)` when the data is tagged:
  the user sees their own write at once. `revalidateTag(tag, "max")` serves stale data while
  it refreshes, so keep it for content where a delay is fine. Its one-argument form is
  deprecated and fails the typecheck.
- For optimistic UI (likes, toggles, reordering), use `useOptimistic`, with rollback on an
  error state. Never use it for money or irreversible actions.

## Auth (BFF)

Use this when the backend has login.

1. `login` Server Action:
   1. validate the input;
   2. POST credentials to the backend;
   3. on success, `setSessionToken(token, ttl)` (httpOnly, Secure, SameSite=Lax);
   4. `redirect(safeNext(next))`.
   Login failures show one generic message; do not reveal whether the account exists.
2. `logout` Server Action: call the backend revoke endpoint if there is one, then
   `clearSession()` and redirect.
3. `requireUser()` in `lib/auth/guard.ts` (server-only):
   - read the session, then call the backend `/me` with `cache()` per request;
   - redirect to login when missing, or return the user DTO;
   - call it in every protected page, DAL function and action;
   - set `package.json` `"nextguard": {"actionGuards": ["requireUser"]}` so that nextguard
     enforces it.
4. `PROTECTED_PATH_PREFIXES` in constants: the proxy redirects early for UX. It is
   **never** the only check.
5. Token refresh. Next.js cannot set or delete a cookie while a Server Component renders, so
   a `getApi` middleware that refreshes on a 401 would lose the rotated token on every page
   load. Refresh where a cookie can be written:
   - a page load with an expired token redirects to a small `/refresh?next=` page, which
     submits a Server Action (or POSTs to a Route Handler);
   - that action refreshes, sets the cookie and returns to `safeNext(next)`; if the refresh
     fails, it clears the session and sends the user to login;
   - a Server Action that gets a 401 can refresh in place and try once more.
   Do not refresh in `proxy.ts`: parallel requests and prefetches would each spend the same
   refresh token, and with rotation the backend reads that as theft. The browser never sees
   either token.

## Tests

- **DAL:** mock `getApi`; assert the path, the params and the body sent.
- **Actions:**
  - mock the DAL, `next/navigation` and `next/cache`;
  - success → revalidate and redirect;
  - each error code → state;
  - an unexpected error → rethrow.
- **Components:** render with `renderWithIntl`; check the error state, the pending state and
  focus.
- **E2E (`E2E_BACKEND=1`)** against the real backend:
  - each journey;
  - each error the user can trigger (duplicate, not found, validation);
  - axe on each error state.
