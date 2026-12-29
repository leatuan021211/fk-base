# Sources (researched 2026-12-09)

These sources were used for fk-frontend/scaffold, fk-frontend/screen, fk-frontend/api, fk-frontend/ux,
fk-frontend/security, fk-workspace/change-request and the frontend-engineer agent. Versions were checked
with `npm view` on the same day: next 16.5.1, react 19.3.1, next-intl 4.17.1,
openapi-fetch 0.17.0, openapi-typescript 7.13.0, vitest 5.1.2, @playwright/test 1.65.2.
Re-checked 2026-12-23: next moved to 16.5.3 for the December security release and
dependency-cruiser to 18.9.1 (advisory GHSA-rfgr-cjwv-66j6 in 17.x). ESLint stays on 9: three
plugins of eslint-config-next 16.5.3 (import, jsx-a11y, react) do not accept 10 yet.

## Next.js (official)
- Next.js 16 release (proxy.ts, Cache Components, async request APIs, Turbopack default,
  `next lint` removed, Node 20.9+): https://nextjs.org/blog/next-16
- Data Security guide (DAL, server-only, DTOs, taint, Server Actions, allowedOrigins,
  encryption key): https://nextjs.org/docs/app/guides/data-security
- Content Security Policy guide (nonce in proxy, strict-dynamic, dynamic rendering, SRI):
  https://nextjs.org/docs/app/guides/content-security-policy
- CVE-2025-29927 middleware authorisation bypass: https://nextjs.org/blog/cve-2025-29927
- Security releases: https://nextjs.org/blog/december-2026-security-release (16.5.2, 15.5.31),
  https://nextjs.org/blog/nextjs-security-update-october-14-2026 (16.4.1, 15.5.28)
- `retry` against `reset` in error.tsx: https://nextjs.org/docs/app/api-reference/file-conventions/error
- Where cookies can be set: https://nextjs.org/docs/app/api-reference/functions/cookies
- `revalidateTag(tag, profile)`: https://nextjs.org/docs/app/api-reference/functions/revalidateTag
- `next analyze`: https://nextjs.org/docs/app/guides/package-bundling
- `priority`, `size` output and other removals: https://nextjs.org/docs/app/guides/upgrading/version-16
- Refreshing tokens without a race: https://supertokens.com/blog/nextjs-app-router-authentication
- The baseline config came from `create-next-app@16.5.1`: `cacheComponents: true` by
  default, Tailwind through `@tailwindcss/turbopack`. The template turns Cache Components
  off; the reason is in fk-frontend/scaffold.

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
- WCAG 2.2, 2.5.8 Target Size (Minimum), AA, 24 px:
  https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html
- axe-core: `target-size` is the only `wcag22aa` rule and is off unless its tag is requested:
  https://github.com/dequelabs/axe-core/blob/develop/doc/rule-descriptions.md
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
