# Sources (researched 2026-12-09)

These sources were read or surveyed to build fk-test-design, fk-test-api, fk-test-ui,
fk-test-db and the qa-engineer agent. Third-party skills were treated as prior art, not
copied.

## Test design
- ISTQB Foundation Level, chapter 4 (black-box techniques: EP, BVA, decision table,
  state transition, use case). University course slides:
  https://www.uio.no/studier/emner/matnat/ifi/IN3240/v26/forelesninger/chapter-4-part-1.pdf
- ISTQB test design techniques skill (thetestingacademy, MIT):
  https://raw.githubusercontent.com/PramodDutta/qaskills/main/seed-skills/istqb-test-design-techniques/SKILL.md
  It covers 2-value vs 3-value BVA, 0-switch and 1-switch coverage, the invalid-transition
  matrix, pairwise (PICT), and how to choose a technique.
- Kent C. Dodds, *The Testing Trophy and Testing Classifications*:
  https://kentcdodds.com/blog/the-testing-trophy-and-testing-classifications
- Testing Library guiding principles and query priority:
  https://testing-library.com/docs/guiding-principles/ ,
  https://testing-library.com/docs/queries/about/

## Agent skills and subagents surveyed
- anthropics/skills `webapp-testing`: native Python Playwright, reconnaissance then
  action, `networkidle`, and `with_server.py` for the server lifecycle.
  https://tessl.io/registry/skills/github/anthropics/skills/webapp-testing
- obra/superpowers `test-driven-development`, `verification-before-completion` and the
  testing anti-patterns: no success claim without fresh evidence; red → green → revert
  → red to prove that a regression test bites.
  https://tessl.io/registry/skills/github/obra/superpowers/verification-before-completion
- VoltAgent awesome-claude-code-subagents: `qa-expert`, `test-automator`.
  https://dev.to/voltagent/100-claude-code-subagent-collection-1eb0
- Case-taxonomy skills (HP/BV/ERR/EDGE matrices, edge-case generators, test-scenarios):
  https://skills.sh/melodic-software/claude-code-plugins/test-case-design ,
  https://tessl.io/registry/skills/github/jpoutrin/product-forge/qa-testing-methodology ,
  https://claudeskills.info/skills/borghei/Claude-Skills/test-scenarios/
  (0xbigboss testing-best-practices: the page returned 404 when fetched.)

## API
- OWASP API Security Top 10 2023: https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- Schemathesis (property-based and stateful OpenAPI testing):
  https://schemathesis.readthedocs.io/en/stable/guides/stateful-testing/

## UI
- Playwright best practices: https://playwright.dev/docs/best-practices
- Playwright accessibility testing (@axe-core/playwright):
  https://playwright.dev/docs/accessibility-testing

## Database
- Testing migrations with Flyway and Testcontainers (real engine, same version):
  https://dev.to/frosnerd/testing-your-database-migrations-with-flyway-and-testcontainers-44fc
- Working with jOOQ and Flyway using Testcontainers:
  https://testcontainers.com/guides/working-with-jooq-flyway-using-testcontainers/
