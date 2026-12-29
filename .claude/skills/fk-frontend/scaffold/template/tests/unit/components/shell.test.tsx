import { screen } from "@testing-library/react";
import { vi } from "vitest";

import { renderWithIntl } from "../../support/render";

const cookieStore = vi.hoisted(() => ({ set: vi.fn() }));
vi.mock("next/headers", () => ({ cookies: async () => cookieStore }));

const { SiteHeader } = await import("@/components/site-header");
const { setLocale } = await import("@/i18n/actions");

describe("SiteHeader", () => {
  it("should show brand, navigation and the current language when rendered in Vietnamese", () => {
    renderWithIntl(<SiteHeader />, "vi");
    expect(screen.getByRole("navigation", { name: "Điều hướng chính" })).toBeVisible();
    expect(screen.getByRole("link", { name: "Trang chủ" })).toHaveAttribute("href", "/");
    expect(screen.getByRole("button", { name: "Tiếng Việt" })).toHaveAttribute(
      "aria-pressed",
      "true",
    );
    expect(screen.getByRole("button", { name: "English" })).toHaveAttribute(
      "aria-pressed",
      "false",
    );
  });
});

describe("setLocale", () => {
  it("should store a supported locale in a cookie when chosen", async () => {
    const data = new FormData();
    data.set("locale", "en");
    await setLocale(data);
    expect(cookieStore.set).toHaveBeenCalledWith(
      "NEXT_LOCALE",
      "en",
      expect.objectContaining({ sameSite: "lax", path: "/" }),
    );
  });

  it.each([["fr"], [null]])(
    "should ignore the value %s when it is not a supported locale",
    async (value) => {
      const data = new FormData();
      if (value) data.set("locale", value);
      await setLocale(data);
      expect(cookieStore.set).not.toHaveBeenCalled();
    },
  );
});
