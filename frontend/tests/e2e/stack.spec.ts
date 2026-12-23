import { expect, test } from "@playwright/test";

// Needs the full stack (make e2e): web calls the api over the internal network (BFF).
test.skip(!process.env.E2E_BACKEND, "set E2E_BACKEND=1 with the backend running (make e2e)");

test.describe("full stack", () => {
  test("should report the api as ready when web reaches it through the BFF", async ({ page }) => {
    await page.goto("/");
    await expect(
      page.getByRole("status").filter({ hasText: /API đã sẵn sàng|The API is ready/ }),
    ).toBeVisible();
  });

  test("should echo a request id when a page is served", async ({ request }) => {
    const response = await request.get("/");
    expect(response.ok()).toBe(true);
    expect(response.headers()["x-request-id"]).toMatch(/^[A-Za-z0-9-]{8,64}$/);
  });
});
