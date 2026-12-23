import { vi } from "vitest";

const fetchMock = vi.fn<typeof fetch>();
vi.mock("next/headers", () => ({ headers: async () => new Headers({ "x-request-id": "req-9" }) }));
vi.mock("next-intl/server", () => ({
  getLocale: async () => "vi",
  getTranslations: async () => (key: string) => `t:${key}`,
}));
vi.mock("@/lib/auth/session", () => ({ getSessionToken: async () => "tok" }));
vi.mock("@/lib/env", () => ({
  serverEnv: () => ({ API_BASE_URL: "http://api.test", NODE_ENV: "test" }),
}));

const { getApi } = await import("@/lib/api/client");
const { getApiStatus } = await import("@/lib/api/health");

beforeEach(() => {
  vi.stubGlobal("fetch", fetchMock);
});

describe("getApi", () => {
  it("should call the backend with language, trace id and token when a request is made", async () => {
    fetchMock.mockResolvedValue(Response.json({ status: "ok" }));
    const { call } = await getApi();
    await expect(call((api) => api.GET("/health/ready"))).resolves.toEqual({ status: "ok" });
    const request = fetchMock.mock.calls[0]?.[0] as Request;
    expect(request.url).toBe("http://api.test/health/ready");
    expect(request.headers.get("accept-language")).toBe("vi");
    expect(request.headers.get("x-request-id")).toBe("req-9");
    expect(request.headers.get("authorization")).toBe("Bearer tok");
  });

  it("should use translated fallback messages when the backend is unreachable", async () => {
    fetchMock.mockRejectedValue(new TypeError("fetch failed"));
    const { call } = await getApi();
    await expect(call((api) => api.GET("/health/ready"))).rejects.toMatchObject({
      code: "API_UNAVAILABLE",
      message: "t:API_UNAVAILABLE",
    });
  });
});

describe("getApiStatus", () => {
  it("should report ok when the backend is ready", async () => {
    fetchMock.mockResolvedValue(Response.json({ status: "ok" }));
    await expect(getApiStatus()).resolves.toEqual({ ok: true });
  });

  it("should report the localised detail and trace id when the backend is not ready", async () => {
    fetchMock.mockResolvedValue(
      Response.json(
        { status: 503, code: "DATABASE_UNAVAILABLE", detail: "DB down", trace_id: "tr" },
        { status: 503 },
      ),
    );
    await expect(getApiStatus()).resolves.toEqual({ ok: false, detail: "DB down", traceId: "tr" });
  });

  it("should rethrow when the failure is not an API error", async () => {
    fetchMock.mockRejectedValue(new RangeError("bug"));
    await expect(getApiStatus()).rejects.toThrow("bug");
  });
});
