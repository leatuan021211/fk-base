---
name: fk-next-security
description: "Secure a Next.js 16 App Router frontend: treat every Server Action, Route Handler and page as a public entry point, keep data access server-only, keep secrets out of NEXT_PUBLIC_, use httpOnly cookies and a nonce CSP, and prevent XSS, open redirects, SSRF and CSRF. nextguard.py scans for violations. Use when building or reviewing frontend code touching auth, data, forms or config, and before every release."
---

# fk-next-security

Sources:
- the Next.js Data Security and Content Security Policy guides;
- the OWASP Next.js Security Cheat Sheet;
- CVE-2025-29927 (authorisation bypass in middleware);
- the Next.js security releases (https://nextjs.org/blog), read on 2026-12-23.

## Gate

```bash
for b in .claude/skills ../.claude/skills "$HOME/.claude/skills"; do [ -d "$b/fk-next-security" ] && NXK="$b" && break; done
python3 "$NXK/fk-next-security/scripts/nextguard.py" .     # 0 findings
npm run lint && npm run typecheck && npm audit --omit=dev   # no high/critical advisories
```

## Rules

1. **Every server entry point is public.**
   - Server Actions are POST endpoints that anyone can call, whatever page they sit on.
     Route Handlers and pages are entry points too.
   - In each one:
     - authenticate (`requireUser()`) and authorise for the **object** (ownership,
       tenant, role);
     - validate the input;
     - return the minimum.
   - Page-level checks do not cover the actions defined on that page.
2. **Proxy is optimistic only.**
   - `proxy.ts` (Node runtime in Next 16) may redirect early for UX.
   - The real check lives in the DAL and the actions, and the backend checks again.
   - CVE-2025-29927 showed middleware-only authorisation being bypassed. Since December
     2026 Next.js treats proxy bypasses as ordinary bugs, not vulnerabilities, so a check
     that exists only in the proxy gets no advisory when it breaks.
3. **Server-only data access.**
   - DAL modules start with `import "server-only"`.
   - Only server code reads `process.env`.
   - Client components get DTOs as props, never ORM or backend records containing hidden
     fields, and never tokens.
   - Taint APIs (`experimental.taint`) can add defence in depth.
4. **Secrets.**
   - Only values that are meant to be public use `NEXT_PUBLIC_`; those are bundled into
     every browser.
   - The backend URL stays server-only (`API_BASE_URL`).
   - `.env*` files are git-ignored except `.env.example`.
   - Self-hosting several instances: set the same `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY` on
     all of them.
5. **Tokens.**
   - Keep the backend token in an **httpOnly, Secure, SameSite=Lax** cookie on the app's
     origin (BFF).
   - Never put tokens in localStorage, sessionStorage, a URL or client state.
   - Rotate the token on login and clear it on logout.
   - Login errors are generic.
6. **CSRF.**
   - Server Actions compare `Origin` to `Host`. Keep
     `experimental.serverActions.allowedOrigins` to the exact proxy hosts; never `*`.
   - Route Handlers that mutate state need the same Origin check, or a CSRF token.
   - Cookies use `SameSite=Lax` or `Strict`.
7. **XSS.**
   - React escapes text. Avoid `dangerouslySetInnerHTML`; if HTML must render, sanitise it
     with DOMPurify on the server and justify it with `// nextguard: ignore[NG006] reason`.
   - Never build `href` or `src` from user input without allowing only `https:` and
     relative URLs (blocks `javascript:`).
8. **CSP and headers.**
   - Use the per-request nonce, `'strict-dynamic'`, `object-src 'none'`,
     `base-uri 'self'`, `form-action 'self'` and `frame-ancestors 'none'`.
   - No `'unsafe-eval'` or `'unsafe-inline'` in production.
   - Send HSTS, nosniff, Referrer-Policy and Permissions-Policy, and drop
     `X-Powered-By`.
   - Third-party scripts need the nonce and an allowlisted origin. Prefer none.
9. **Redirects and URLs.**
   - Pass a `next=` value to `redirect()` only after it is validated as a same-site
     relative path: it starts with `/`, not `//`, and has no scheme.
   - `images.remotePatterns` lists exact hosts and paths, never `**`.
   - Keep `dangerouslyAllowLocalIP` off (SSRF).
   - User-supplied URLs in `<Link href>` can run script through prefetch without a click
     (GHSA-v7pf-f7p7-pj9g, fixed in 16.5.2): allow same-site paths only.
   - Never fetch user-supplied URLs on the server without an allowlist.
10. **Caching.**
    - Per-user data is never cached in a shared cache.
    - With Cache Components, cache keys include the verified user, tenant or permission
      version, never raw cookies.
    - Invalidate the cache when permissions change.
11. **Errors and logs.**
    - Production errors show the message and a reference only.
    - Logs never contain tokens, passwords or personal data.
    - `productionBrowserSourceMaps` stays false.
12. **Dependencies.**
    - Pin Next.js to a patched release: at least **16.5.2** or **15.5.31** (December 2026:
      five high-severity fixes). October 2026 fixed two critical remote-code-execution bugs
      (16.4.1, 15.5.28; image optimisation also needs `sharp` ≥ 0.35.5).
    - Read the release posts too. On 2026-12-23 `npm audit` reported nothing for
      `next@16.5.1`, eight days after its fixes were published.
    - `npm audit` runs in CI.
    - Review new packages: maintenance, downloads, install scripts.

## nextguard rules

| Rule | Catches |
|---|---|
| NG001 | secret-looking `NEXT_PUBLIC_*` in code or `.env*` |
| NG002 | a client component importing the DAL, API client, session, env, `next/headers` or `server-only` |
| NG003 | a client component reading a non-public `process.env` |
| NG004 | `fetch()` in a client component (bypasses the BFF) |
| NG005 | `dal.ts`, `lib/auth/*`, `lib/env.ts` or `lib/api/client.ts` without `import "server-only"` |
| NG006 | `dangerouslySetInnerHTML` |
| NG007 | a token or session in web storage |
| NG008 | `eval` / `new Function` |
| NG009 | a Server Action without a guard call (set `package.json` `nextguard.actionGuards`) |
| NG010 | browser source maps, `images.domains`, wildcard image hosts, local-IP images, `allowedOrigins: '*'` |
| NG011 | `middleware.ts` present (use `proxy.ts`; never auth-only) |
| NG012 | `redirect()` to request data (open redirect) |
| NG013 | a session or token cookie without `httpOnly: true` |
| NG014 | `target="_blank"` without `rel="noopener noreferrer"` |
| NG015 | `NEXT_PUBLIC_*API*URL`: the browser would call the backend directly |

## Security tests (with `fk-test-ui` and `fk-test-api`)

- Call each Server Action and Route Handler directly, without a session, as the wrong owner
  and as the wrong role. It must be refused and nothing may change.
- Check that the response headers contain the CSP with a nonce, and that the page has no
  console CSP violations.
- Put `<script>` and `javascript:` payloads in every text field. They render as text.
- Send `next=//evil.example` and `next=https://evil.example` to login. The redirect stays
  same-site.
- Log in as user A, then load user B's page: per-user caches must not leak.
