import { vi } from "vitest";

const store = { get: vi.fn(), set: vi.fn(), delete: vi.fn() };
vi.mock("next/headers", () => ({ cookies: async () => store }));

const { clearSession, getSessionToken, setSessionToken } = await import("@/lib/auth/session");

describe("session cookie", () => {
  it("should return the token when the cookie exists", async () => {
    store.get.mockReturnValue({ value: "tok" });
    await expect(getSessionToken()).resolves.toBe("tok");
  });

  it("should return undefined when there is no cookie", async () => {
    store.get.mockReturnValue(undefined);
    await expect(getSessionToken()).resolves.toBeUndefined();
  });

  it("should set an httpOnly lax cookie when storing a token", async () => {
    await setSessionToken("tok", 60);
    expect(store.set).toHaveBeenCalledWith(
      "session",
      "tok",
      expect.objectContaining({ httpOnly: true, sameSite: "lax", path: "/", maxAge: 60 }),
    );
  });

  it("should mark the cookie secure when running in production", async () => {
    vi.stubEnv("NODE_ENV", "production");
    await setSessionToken("tok");
    expect(store.set).toHaveBeenLastCalledWith(
      "session",
      "tok",
      expect.objectContaining({ secure: true }),
    );
  });

  it("should delete the cookie when clearing the session", async () => {
    await clearSession();
    expect(store.delete).toHaveBeenCalledWith("session");
  });
});
