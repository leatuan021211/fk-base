---
name: fk-test-ui
description: "Write and run UI and end-to-end tests with Playwright and component tests with Testing Library: user journeys, forms, every UI state, auth and roles, accessibility with axe, responsive runs, EN/VI copy, visual snapshots. Use when a feature has screens to test, the TC doc has ui or e2e cases, or a page or flow must be verified in the browser."
---

# fk-test-ui

Input: a TC catalogue from `fk-test-design` and the UI and WF docs. E2E is the most expensive
level: use it for real journeys, integration between screens, a11y and browser differences.
Prove boundaries and rules at api or unit level, and check **one** representative error per class
here. A component's states and events belong in a Testing Library test.

## Rules

1. Locate by `getByRole(role, { name })`, then label, then text; `getByTestId` last; never CSS or
   XPath. A control that cannot be found by role or label is an **a11y bug**: report it.
2. Web-first assertions only (`await expect(locator)…`). Never `expect(await locator.isVisible())`
   and never `waitForTimeout`.
3. Each test creates its own data through the API. Log in once per role in a setup project and
   reuse `storageState`.
4. Look before you write: open the page, wait for its `h1` (not `networkidle`), read the
   accessibility snapshot, then write locators from what is there.
5. A `console.error` or failed request during a happy-path test fails it.
6. A test that passes only on retry is flaky: fix the cause (a missing wait, shared data, the
   clock).

## Mocking the backend

`page.route()` sees only requests the **browser** sends. In an fk-next-scaffold app the Next.js
server calls the backend (BFF), so a `page.route('**/api/v1/…')` mock is never hit and the test
quietly runs against the real backend.

| The API is called by | Mock with |
|---|---|
| the browser (SPA, client fetch) | `page.route()`; assert that the handler ran |
| the Next.js server (BFF, Server Actions) | first choice: produce the error for real (create the duplicate, then submit it). For 500, 503 and slow replies: point `API_BASE_URL` at a stub server started by `webServer`, or test the state as a component with the DAL or action mocked in Vitest |

## Cases people forget

| Category | Case |
|---|---|
| HP | after the UI confirms, check the API or DB too |
| ALT | keyboard only; deep link and refresh in the middle of the flow |
| VAL | the message appears with `aria-invalid` and focus, and the other values stay |
| EDGE | long names; Vietnamese diacritics; one item; slow network without layout jump |
| ERR | the backend `detail` is shown, never raw JSON; the button is disabled while pending |
| AUTH | logged out → login → back to the page; a forbidden URL typed by hand; session expiry mid-flow |
| STATE | every state in the UI doc shown on purpose; browser back and forward |
| COMPAT | 360, 768 and 1440 px; Chromium, Firefox, WebKit; EN and VI without overflow |

## Accessibility

```ts
import AxeBuilder from '@axe-core/playwright';
test('should have no WCAG A/AA violations when the form shows errors', async ({ page }) => {   // A11Y-01
  await page.goto('/products/new');
  await page.getByRole('button', { name: 'Create' }).click();          // reach the state first
  const results = await new AxeBuilder({ page })
    .withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'])   // 22aa adds target-size, off by default
    .analyze();
  expect(results.violations).toEqual([]);
});
```

- Scan **each state**: empty, error, an open dialog or menu. For a known issue use
  `disableRules([id])` with a ticket, not a broad `exclude()`.
- axe finds only part of the problems. Keyboard and screen-reader checks stay as MAN cases.

## Run and report

```bash
npx playwright test --project=chromium -g "A11Y|HP"
npx playwright show-trace <trace.zip>
```

Screenshots need a fixed OS, browser, viewport, locale and `page.clock`. Record results in the TC
doc, with the trace or screenshot path for each failure.
