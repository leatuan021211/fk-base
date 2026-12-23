---
name: fk-next-security
description: "Secure a Next.js 16 App Router frontend: treat every Server Action, Route Handler and page as a public entry point, keep data access server-only and secrets out of NEXT_PUBLIC_, use httpOnly cookies and a nonce CSP, and prevent XSS, open redirects, SSRF and CSRF. nextguard.py scans for violations. Use when building or reviewing frontend code touching auth, data, forms or config, and before every release."
---

# fk-next-security

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/nextguard.py" .        # 0 findings; --help lists rules NG001-NG015
npm run lint && npm run typecheck && npm audit --omit=dev   # no high or critical advisory
```

Silence a line only with a reason: `// nextguard: ignore[NG006] <reason>`. Turn on NG009 with
`package.json` `"nextguard": {"actionGuards": ["requireUser"]}`. nextguard already covers web
storage, client `fetch`, missing `server-only`, cookie flags, wildcard image hosts, source maps and
`target="_blank"`; the rules below are what it cannot see.

## Rules

1. **Every server entry point is public.** Anyone can POST to a Server Action, whatever page it sits
   on. Inside each action, Route Handler and page: authenticate, authorise for the **object** (owner,
   tenant, role), validate, return the minimum. A page-level check does not cover its actions.
2. **The proxy is optimistic only.** `proxy.ts` may redirect early for UX; the real check lives in
   the DAL and actions, and again in the backend. CVE-2025-29927 bypassed middleware-only
   authorisation. Since December 2026 Next.js treats proxy bypasses as ordinary bugs, so a check that
   exists only there gets no advisory when it breaks.
3. **Client components get DTOs**, never raw backend records with hidden fields, and never tokens.
4. **Secrets:** `API_BASE_URL` stays server-only. Several instances need the same
   `NEXT_SERVER_ACTIONS_ENCRYPTION_KEY`.
5. **Tokens** live in an httpOnly, Secure, SameSite=Lax cookie on the app's origin (BFF). Rotate on
   login, clear on logout. Login errors are generic.
6. **CSRF:** Server Actions compare `Origin` to `Host`; keep `allowedOrigins` to exact proxy hosts. A
   Route Handler that changes state needs its own Origin check or token.
7. **XSS:** if HTML must render, sanitise it with DOMPurify on the server. Allow only `https:` and
   relative URLs in an `href` or `src` built from user input.
8. **CSP:** per-request nonce, `'strict-dynamic'`, and no `'unsafe-inline'` or `'unsafe-eval'` in
   production. Prefer no third-party scripts.
9. **URLs from users:**
   - `next=` must start with `/`, not `//`, and have no scheme.
   - In `<Link href>`, allow same-site paths only: before 16.5.2 prefetch could run a script without
     a click (GHSA-v7pf-f7p7-pj9g).
   - Never fetch one on the server without an allowlist; keep `dangerouslyAllowLocalIP` off.
10. **Caching:** never put per-user data in a shared cache. With Cache Components, the key includes
    the verified user, tenant or permission version, never raw cookies.
11. **Logs** hold no tokens, passwords or personal data; users see a message and a reference only.
12. **Next.js version:** at least **16.5.2** or **15.5.31** (December 2026, five high-severity
    fixes). October 2026 fixed two critical remote-code-execution bugs (16.4.1, 15.5.28; image
    optimisation also needs `sharp` ≥ 0.35.5). Read the release posts at https://nextjs.org/blog as
    well: on 2026-12-23 `npm audit` reported nothing for `next@16.5.1`, eight days after its fixes
    were published.

## Tests (with `fk-test-ui` and `fk-test-api`)

- Call each Server Action and Route Handler directly with no session, as the wrong owner and as the
  wrong role: refused, and nothing changed.
- `<script>` and `javascript:` in every text field render as text, with no CSP violation in the
  console.
- `next=//evil.example` and `next=https://evil.example` stay same-site.
- Log in as A, then load B's page: no per-user cache leaks.
