---
name: fk-test-ui
description: "Write and run UI and end-to-end tests with Playwright and component tests with Testing Library: user journeys, forms, every UI state, auth and roles, accessibility with axe, responsive runs, EN/VI copy, visual snapshots. Use when a feature has screens to test, the TC doc has ui or e2e cases, or a page or flow must be verified in the browser."
---

# fk-test-ui

Prerequisite: a TC catalogue from `fk-test-design` and the UI or WF docs, which list the
screens, states, validation and copy. E2E is the most expensive level, so test here only
what needs a browser:
- real journeys;
- integration between screens;
- state rendering;
- a11y;
- browser differences.

Prove boundaries and rules at the api or unit level, and in the UI check one
representative error per class.

## Choose the level

| What | Tool | Level |
|---|---|---|
| a component renders each state, fires events, shows field errors | Testing Library (+ Vitest/Jest), or Playwright component testing | component |
| a whole journey through the real front end and API | Playwright test | e2e |
| how the UI shows backend errors and slow responses | where the mock goes depends on who calls the API: see [Mocking the backend](#mocking-the-backend) | component, or e2e |
| accessibility | `@axe-core/playwright`, plus a keyboard walk-through | e2e or component |
| visual regressions | `expect(page).toHaveScreenshot()` | e2e (fixed OS and browser) |

## Rules (from the Playwright and Testing Library guidance)

1. **Test user-visible behaviour.** Assert what the user sees and can do, never class
   names, component state or DOM structure.
2. **Locator priority:**
   - `getByRole(role, { name })`;
   - then `getByLabel`, `getByPlaceholder`, `getByText`, `getByAltText`, `getByTitle`;
   - last, `getByTestId`.
   - Never CSS or XPath tied to layout.
   - Narrow a locator with chaining or `.filter({ hasText })`.
   - A screen that cannot be located by role or label has an **a11y bug**: report it.
3. **Web-first assertions** that auto-wait: `await expect(locator).toBeVisible()`,
   `toHaveText`, `toHaveURL`, `toBeDisabled`, `toHaveAccessibleName`.
   - Never `expect(await locator.isVisible())`.
   - Never `waitForTimeout`.
4. **Isolation:**
   - each test gets a fresh browser context;
   - it creates its own data through the API or a seed fixture, not through the UI of
     another feature;
   - log in once in a setup project and reuse `storageState`, one file per role.
5. **Don't test third parties.** Mock them. Use mocks for error, empty and slow states that
   are hard to produce for real, and check that the mock was hit.
6. **Stable data and environment:** fixed seed data, a fixed clock (`page.clock`), a
   fixed viewport and locale, and the OS and browser pinned for screenshots.
7. **Tooling:**
   - lint with `@typescript-eslint/no-floating-promises`;
   - capture traces on the first retry (`trace: 'on-first-retry'`);
   - use `expect.soft` when checking several fields of one screen;
   - shard on CI;
   - run Chromium, Firefox and WebKit projects for COMPAT.

## Case recipes by category

| Category | Recipe |
|---|---|
| HP | the full journey: from where the user arrives, through the form, to the confirmation; then verify through the UI (a list shows the item) **and** the API or DB |
| ALT | optional fields; each valid option; keyboard instead of mouse; deep link and refresh in the middle of the flow |
| VAL | submit empty → each required field shows its inline message (exact copy) and gets `aria-invalid` and focus; the form keeps the other values; **the submit button is not the only guard**, because the API rejects as well |
| BV | the input `maxlength` matches the API limit; typing max+1 is blocked or shows TEXT_TOO_LONG copy; number inputs respect min and max |
| EDGE | long names wrap or truncate with a tooltip; Vietnamese diacritics render; empty list → **empty state**; one item; many items → pagination or virtual scroll; slow network → **loading state** without layout jump |
| RULE / ERR | mock 409/422/404/500/503 per endpoint → the right message (the backend `detail` or a mapped copy), no raw JSON or stack trace, retry where specified, no double submit (button disabled while pending) |
| AUTH | logged out → redirect to login, then return after login; a role without permission sees no control **and** gets a forbidden page when typing the URL; session expiry in the middle of a flow |
| STATE | each UI state from the UI doc (empty, loading, error, partial, success) shows on purpose; browser back and forward keep the state consistent |
| A11Y | axe scan with no violations for WCAG 2.2 A/AA; keyboard-only completion of the HP; visible focus; logical focus order; dialogs trap and return focus; errors announced (`role="alert"` or `aria-live`); contrast (see `fk-design-tokens`) |
| COMPAT | 360 px, 768 px and 1440 px viewports; three browser engines; EN and VI copy without overflow; date, number and currency formats per locale |
| REG | screenshots of key screens; one test per fixed UI bug |

## Patterns (TypeScript; the Python API has the same names in snake_case)

```ts
test.describe('Create product', () => {
  test('should show the product in the list when the form is valid', async ({ page }) => {   // HP-01
    await page.goto('/products/new');
    await page.getByLabel('Name').fill('Trà sen');
    await page.getByRole('button', { name: 'Create' }).click();
    await expect(page.getByRole('status')).toHaveText('Product created');
    await expect(page.getByRole('row', { name: /Trà sen/ })).toBeVisible();
  });

  test('should show the name-taken message when the name exists', async ({ page }) => {   // ERR-02
    const name = `Tea ${Date.now()}`;
    await createProduct(page, name);                                     // a real 409: no mock needed
    await page.goto('/products/new');
    await page.getByLabel('Name').fill(name);
    await page.getByRole('button', { name: 'Create' }).click();
    await expect(page.getByRole('alert')).toContainText('already exists');
    await expect(page.getByLabel('Name')).toHaveValue(name);             // input kept
  });
});
```

### Mocking the backend

`page.route()` sees only requests the **browser** sends. In an fk-next-scaffold app the Next.js
server calls the backend (BFF), so a `page.route('**/api/v1/…')` mock is never hit and the test
quietly runs against the real backend.

| The API is called by | Mock with |
|---|---|
| the browser (SPA, client fetch) | `page.route()`; assert that the handler ran |
| the Next.js server (BFF, Server Actions) | first choice: produce the error for real, as above. For 500, 503 and slow replies: point `API_BASE_URL` at a small stub server started by `webServer`, or test the state as a component with the DAL or action mocked in Vitest |

```ts
import AxeBuilder from '@axe-core/playwright';
test('should have no WCAG A/AA violations when the form shows errors', async ({ page }) => {   // A11Y-01
  await page.goto('/products/new');
  await page.getByRole('button', { name: 'Create' }).click();          // put the page in its error state first
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])   // 22aa adds target-size, off by default
    .analyze();
  expect(results.violations).toEqual([]);
});
```

How to use axe well:
- scan **each state**: empty, error, an open dialog or menu (wait for it before
  `analyze()`);
- use `include()` to scope the scan to new components;
- for known issues, prefer `disableRules([id])` with a ticket over a broad `exclude()`.

Automated scans find only part of the WCAG issues, so the keyboard and screen-reader
checks remain manual cases (MAN-xx) in the TC doc.

Configuration essentials (`playwright.config.ts`):
- `use: { baseURL, trace: 'on-first-retry', locale: 'en-US', timezoneId: 'Asia/Ho_Chi_Minh' }`;
- projects for `chromium`, `firefox`, `webkit` and one mobile device;
- a `setup` project that logs in each role and saves its `storageState`;
- `webServer` starts the front end and API for local runs.

Agent workflow (from Anthropic's `webapp-testing` skill):
1. **Reconnaissance first.** Open the page, wait for its `h1` or main content to be visible
   (not `networkidle`, which Playwright discourages for tests), take a screenshot or read the
   accessibility snapshot, then write the locators from what is actually there.
2. Act and assert.
3. Capture the console errors. Any `console.error` or failed request during an HP test
   fails the test.

## Run and report

```bash
npx playwright test                         # all projects
npx playwright test --project=chromium -g "A11Y|HP"
npx playwright test --ui                    # debug locally; on CI read the trace: npx playwright show-trace
```

Record the results in the TC doc. For a failure, attach the trace or screenshot path.
A test is flaky if it passes only on retry: fix the cause (a missing web-first wait,
shared data, a clock), never add `waitForTimeout`.
