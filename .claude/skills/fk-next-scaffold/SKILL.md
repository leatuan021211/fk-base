---
name: fk-next-scaffold
description: Create a Next.js 16 frontend (App Router, React 19, strict TypeScript) for the fk-py backend, with EN/VI via next-intl, a typed server-only API client, the BFF session pattern, a nonce CSP, accessible UI primitives, ESLint rules against magic values, Vitest at 90% coverage and Playwright with axe. Use when starting a web frontend, or when asked how the frontend is structured or why.
---

# fk-next-scaffold

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scaffold.py" frontend --name my-web --app-name "My App"
cd frontend && npm install && cp .env.example .env.local
npm run api:types      # backend running on :8000, or API_SCHEMA_URL=/path/openapi.json
npm run check          # eslint (0 warnings) + prettier --check + tsc + dependency rules + vitest (coverage >= 90%)
npm run format         # Prettier; generated files are in .prettierignore
npm run build && npm run e2e -- --project=chromium
```

Then add screens with `fk-next-screen`.

## Layout

```
src/
  proxy.ts              CSP nonce, x-request-id, optimistic redirect for PROTECTED_PATH_PREFIXES
  app/                  routes only: layout, page, loading, error, not-found
  features/<entity>/    constants, dal (server-only), actions ("use server"), components/
  components/ui/        Alert, Field, SubmitButton, EmptyState, Skeleton, Pagination
  lib/
    constants.ts        every number, header, cookie, path and status the app uses
    api/                schema.d.ts (generated), client.ts, call.ts, errors.ts, middleware.ts
    auth/session.ts     httpOnly session cookie: get, set, clear
    actions/form-state  FormState, readValues, toErrorState
    security/csp.ts, env.ts (zod, fails closed), pagination.ts, navigation.ts ([fk-next-screen] marker)
  i18n/                 locale from cookie -> Accept-Language -> default; setLocale action
  messages/en.json, vi.json   typed keys: a missing key fails typecheck
tests/unit, tests/e2e, tests/support
```

## Decisions in the template

Record a change to any of these in an ADR.

| Decision | Why | Revisit when |
|---|---|---|
| **BFF:** the browser never calls the backend | the token stays in an httpOnly cookie; one origin; no CORS | a public, cacheable API serves many clients |
| **Dynamic rendering** (`cacheComponents: false`) | the nonce CSP needs a per-request render | a public section appears: Cache Components and an SRI-based CSP for it |
| **next-intl without URL prefixes** | an internal app with a language toggle | SEO needs per-language URLs: `[locale]` routing |
| **The backend validates** | one set of rules and codes, already localised | a field needs instant feedback: add a client hint, keep the server check |
| **Server Actions + `useActionState`** | works without JS, token stays server-side, pending state | — |
| **`proxy.ts` checks are optimistic only** | CVE-2025-29927: a proxy alone is not authorisation | never |

Sources: [references/sources.md](references/sources.md).

## Enforced by the gates

- ESLint: no magic numbers outside `constants.ts`; no literal text in JSX (it comes from
  `messages/*.json`). A test checks that EN and VI have the same keys and placeholders.
- `.dependency-cruiser.cjs`: nothing imports a route file; `components/ui` never imports `features/`
  or `lib/api|auth|env`; features never import each other; `lib/` never imports features or
  components; no cycles.
- Tests are `it("should <expectation> when <condition>")` inside `describe(<Subject>)`.
- The container runs `output: "standalone"` as the `node` user. Set `API_BASE_URL` to the api's
  internal address, such as `http://api:8000`.

## After scaffolding

1. Replace the placeholder tokens in `globals.css` with the chosen DS direction (`fk-design-tokens`).
2. If the app has login, follow `fk-next-api` §Auth.
3. `npm run check` and nextguard (`fk-next-security`) are both clean.
