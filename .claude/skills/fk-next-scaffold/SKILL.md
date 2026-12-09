---
name: fk-next-scaffold
description: Create a Next.js 16 frontend (App Router, React 19, strict TypeScript) for the fk-py backend. It includes EN/VI i18n with next-intl, a server-only typed API client generated from the backend OpenAPI, the BFF session pattern (httpOnly cookie), RFC 9457 error mapping to form fields, a proxy.ts with a nonce CSP and optimistic auth redirects, security headers, accessible UI primitives, ESLint rules against magic numbers and hard-coded text, Vitest with Testing Library (90% coverage gate), and Playwright with axe. Use when starting a web frontend, or when asked how the frontend is structured or why.
---

# fk-next-scaffold

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-next-scaffold" ] && NXK="$b" && break; done
python3 "$NXK/fk-next-scaffold/scripts/scaffold.py" frontend --name my-web --app-name "My App"
cd frontend && npm install && cp .env.example .env.local
npm run api:types      # backend running on :8000, or API_SCHEMA_URL=/path/openapi.json
npm run check          # eslint (0 warnings) + prettier --check + tsc + vitest (coverage >= 90%) + deps
npm run format         # Prettier (printWidth 100); generated files are in .prettierignore
npm run build && npm run e2e -- --project=chromium
```

Then add screens with `fk-next-screen`.

## Layout

```
src/
  proxy.ts              network boundary: CSP nonce, x-request-id, optimistic redirect for PROTECTED_PATH_PREFIXES
  app/                  routes only: layout (lang, skip link, header), page, loading, error, not-found
  features/<entity>/    constants, dal (server-only), actions ("use server"), components/
  components/ui/        Alert, Field, SubmitButton, EmptyState, Skeleton, Pagination (accessible primitives)
  lib/
    constants.ts        every number, header, cookie, path and status the app uses
    api/                schema.d.ts (generated), client.ts (server-only, typed), call.ts, errors.ts, middleware.ts
    auth/session.ts     httpOnly session cookie (BFF): get, set, clear
    actions/form-state  FormState, readValues, toErrorState (backend problem -> form message + field errors)
    security/csp.ts     CSP builder, protected-path matcher
    env.ts              server env validated with zod, fails closed
    pagination.ts       parsePage (search params never throw)
    navigation.ts       NAV_ITEMS (+ [fk-next-screen] marker)
  i18n/                 config (locales, negotiate), request (cookie -> Accept-Language -> default), actions (setLocale)
  messages/en.json, vi.json   typed keys (global.d.ts): a missing key fails typecheck
tests/unit (Vitest + Testing Library), tests/e2e (Playwright + axe), tests/support
```

## Decisions in the template

Record any change to these in an ADR.

| Decision | Why | Revisit when |
|---|---|---|
| **BFF:** the browser never calls the backend; the DAL calls it server-side | The token stays in an httpOnly cookie; one origin; the backend URL stays private; no CORS | A public, cacheable API serves many clients |
| **Dynamic rendering** (`cacheComponents: false`) | The nonce CSP needs a per-request render; pages show per-user data | A marketing or public section appears: give it Cache Components and an SRI-based CSP |
| **next-intl without URL prefixes:** cookie, then Accept-Language | An internal app with a language toggle; simple proxy | SEO needs per-language URLs: switch to `[locale]` routing |
| **The backend is the source of validation truth** | One set of rules and codes (fk-py-errors); messages are already localised | Instant feedback is needed for a field: add a client hint, but keep the server check |
| **Server Actions + `useActionState`** for mutations | Works without JS, keeps the token server-side, gives a pending state | — |
| **Node runtime `proxy.ts`** with **optimistic** checks only | CVE-2025-29927: a proxy or middleware alone is not authorisation | never |

## Rules the scaffold enforces

- **No magic values:**
  - `@typescript-eslint/no-magic-numbers`, except in `constants.ts` and tests;
  - `react/jsx-no-literals`: user-facing text comes only from `messages/*.json`.
- **Typed end to end:**
  - `strict` and `noUncheckedIndexedAccess`;
  - API types are generated from the backend's OpenAPI;
  - message keys are typed.
- **Security defaults:**
  - CSP with `'nonce-…' 'strict-dynamic'`, `frame-ancestors 'none'`, `object-src 'none'`;
  - HSTS, nosniff, Referrer-Policy and Permissions-Policy headers;
  - no `X-Powered-By`; no browser source maps;
  - `images.remotePatterns` empty.
- **Dependency rules** (`.dependency-cruiser.cjs`, run by `npm run deps` inside `npm run check`):
  - nothing imports a route file in `src/app/`;
  - `components/ui` never imports `features/` or `lib/api|auth|env`;
  - a feature never imports another feature; `lib/` never imports features or components;
  - no cycles, no unresolvable imports.
- **Container:** `output: "standalone"` and a multi-stage `Dockerfile` (`npm ci` → build →
  `node server.js` as the `node` user, healthcheck on `/favicon.ico`). Set
  `API_BASE_URL` to the api's internal address, such as `http://api:8000`.
- **Tests:**
  - `it("should <expectation> when <condition>")`, grouped with `describe(<Subject>)`;
  - `vitest` coverage thresholds of 90% on `src/lib`, `src/i18n`, `src/components` and `src/features`;
  - a message-catalogue test checks that EN and VI have the same keys and the same placeholders.

## After scaffolding

1. Replace the placeholder tokens in `globals.css` with the chosen DS direction (output of
   `fk-design-tokens`).
2. If the app has login, add the backend login endpoint, then a `login` Server Action that
   calls it and `setSessionToken()`. Also add `PROTECTED_PATH_PREFIXES` and a `requireUser()`
   guard. See `fk-next-api` §Auth.
3. Run `npm run check` and `python3 "$NXK/fk-next-security/scripts/nextguard.py" .`.
   Both must be clean.
