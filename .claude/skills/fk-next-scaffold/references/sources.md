# Sources (researched 2026-12-09)

These sources were used for fk-next-scaffold, fk-next-screen, fk-next-api, fk-next-ux,
fk-next-security, fk-change-request and the frontend-engineer agent. Versions were checked
with `npm view` on the same day: next 16.5.1, react 19.3.1, next-intl 4.17.1,
openapi-fetch 0.17.0, openapi-typescript 7.13.0, vitest 5.1.2, @playwright/test 1.65.2.

## Next.js (official)
- Next.js 16 release (proxy.ts, Cache Components, async request APIs, Turbopack default,
  `next lint` removed, Node 20.9+): https://nextjs.org/blog/next-16
- Data Security guide (DAL, server-only, DTOs, taint, Server Actions, allowedOrigins,
  encryption key): https://nextjs.org/docs/app/guides/data-security
- Content Security Policy guide (nonce in proxy, strict-dynamic, dynamic rendering, SRI):
  https://nextjs.org/docs/app/guides/content-security-policy
- CVE-2025-29927 middleware authorisation bypass: https://nextjs.org/blog/cve-2025-29927
- The baseline config came from `create-next-app@16.5.1`: `cacheComponents: true` by
  default, Tailwind through `@tailwindcss/turbopack`. The template turns Cache Components
  off; the reason is in fk-next-scaffold.

## Security
- OWASP Next.js Security Cheat Sheet:
  https://cheatsheetseries.owasp.org/cheatsheets/Nextjs_Security_Cheat_Sheet.html
- BFF pattern for external backends (httpOnly cookie on the Next origin):
  https://auth0.com/blog/things-developers-get-wrong-about-the-backend-for-frontend-pattern/ ,
  https://dev.to/favour_okpara_9dc22591b2f/implementing-secure-authentication-in-nextjs-with-external-apis-a-bff-pattern-approach-hmg

## API integration
- openapi-fetch (createClient, `{data, error, response}`, middleware):
  https://openapi-ts.dev/openapi-fetch/
- FastAPI client generation (OpenAPI 3.1): https://fastapi.tiangolo.com/advanced/generate-clients/

## UX and performance
- Vercel react-best-practices agent skill: 70 rules in 8 priority categories (waterfalls,
  bundle, server, client fetching, re-render, rendering, JS, advanced):
  https://github.com/vercel-labs/agent-skills (skills/react-best-practices)
- Core Web Vitals in Next.js: https://vercel.com/kb/guide/how-to-improve-core-web-vitals.md ;
  INP and Suspense: https://vercel.com/blog/improving-interaction-to-next-paint-with-react-18-and-suspense
- next-intl App Router setup: https://next-intl.dev/docs/getting-started/app-router

## Requirements, wireframe → code, change control
- Agent skills surveyed:
  - user stories and INVEST: skills.sh/b33eep/claude-code-setup/user-stories;
  - requirements quality: skills.sh/melodic-software/claude-code-plugins/requirements-quality;
  - wireframe-to-spec: skills.sh/duc01226/easy-claude/wireframe-to-spec;
  - claude-wireframe-skill: https://github.com/Magdoub/claude-wireframe-skill/ ;
  - Next.js subagents: claudeskills.info/subagents/nextjs-dev/.
  None covered wireframe → Next.js → backend end to end, so the screen brief and generator
  here are original.
- Change control (accepted/rejected columns, never delete rejected items, deferred status,
  decision rationale): https://miro.com/templates/change-control-process/ ,
  https://microsoft.github.io/code-with-engineering-playbook/design/design-reviews/decision-log/
