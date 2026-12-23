---
name: fk-next-api
description: "Integrate a Next.js App Router frontend with the FastAPI backend: types generated from OpenAPI, a server-only data access layer, RFC 9457 error mapping, Server Actions, pagination, BFF login with httpOnly cookies. Use when a screen needs backend data or mutations, the backend contract changes, or authentication is wired."
---

# fk-next-api

## Contract

```bash
npm run api:types      # backend /openapi.json -> src/lib/api/schema.d.ts
npm run typecheck      # every call that no longer matches the contract fails here
```

Run it after **every** backend change to routes or schemas and commit the generated file with the
change that uses it. Use `components["schemas"]["ProductRead"]`; never hand-write response types. In
CI, generate from the backend commit being deployed: a diff is contract drift.

## Data access layer

- `features/<x>/dal.ts` starts with `import "server-only"` and is the only code that calls
  `getApi()`, which adds `Accept-Language`, `x-request-id` and the session's bearer token.
- Pages and layouts call DAL functions directly; client components get props or call a Server Action.
- Return the **minimal DTO** the UI needs. The backend filters by role; the DAL must not widen that.

## Errors

`callApi` turns a failed response into `ApiError(problem)`:

| Backend result | UI |
|---|---|
| 422 with `errors[]` | `toErrorState` puts each message under its field (`body.name` → `name`); the summary takes focus |
| 409 or 422 business code | the summary shows `detail`; `FIELD_FOR_CODE` also places it on the field |
| 404 on read / on mutate | `notFound()` / an inline message, and the list is refreshed |
| 401 | redirect to login with a same-site `next=`; clear the session in a Server Action or Route Handler, never while a page renders |
| 403 | the forbidden message |
| 503, 504, network down (`API_UNAVAILABLE`) | an inline alert with retry; the input is kept |
| other 5xx | `detail` and the trace id |
| an unexpected exception | re-thrown to `error.tsx` |

Messages arrive from the backend in the user's language. The frontend owns only `API_UNAVAILABLE`
and `UNEXPECTED_RESPONSE`.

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
  revalidatePath(PRODUCT_ROUTE);
  redirect(productStatusRoute("created"));      // outside try: redirect() throws by design
}
```

- An action is a public POST endpoint: authorise and validate inside it (`fk-next-security`).
- `revalidatePath(path)` or `updateTag(tag)`: the user sees their own write at once.
  `revalidateTag(tag, "max")` serves stale data while it refreshes; its one-argument form is
  deprecated and fails the typecheck.
- `useOptimistic` suits likes, toggles and reordering, with rollback on error. Never use it for money
  or irreversible actions.

## Auth (BFF)

1. **`login` action:** POST credentials to the backend, `setSessionToken(token, ttl)`,
   `redirect(safeNext(next))`. One generic failure message.
2. **`logout` action:** call the backend revoke endpoint if there is one, `clearSession()`, redirect.
3. **`requireUser()`** in `lib/auth/guard.ts`: read the session, call the backend `/me` with
   `cache()` per request, redirect to login when missing. Call it in every protected page, DAL
   function and action, and set `package.json` `"nextguard": {"actionGuards": ["requireUser"]}`.
4. **`PROTECTED_PATH_PREFIXES`** makes the proxy redirect early. It is never the only check.
5. **Token refresh:** Next.js cannot set a cookie while a Server Component renders, so a `getApi`
   middleware that refreshes on a 401 would lose the rotated token on every page load.
   - A page load with an expired token redirects to a small `/refresh?next=` page, which submits a
     Server Action (or POSTs to a Route Handler). That refreshes, sets the cookie and returns to
     `safeNext(next)`; if it fails, it clears the session and sends the user to login.
   - A Server Action that gets a 401 can refresh in place and try once more.
   - Do not refresh in `proxy.ts`: parallel requests and prefetches would each spend the same refresh
     token, and with rotation the backend reads that as theft.

## Tests

- **DAL:** mock `getApi`; assert path, params and body.
- **Actions:** mock the DAL, `next/navigation` and `next/cache`; success → revalidate and redirect;
  each code → state; an unexpected error → rethrow.
- **E2E** with `E2E_BACKEND=1`: each journey and each error the user can trigger (`fk-test-ui`).
