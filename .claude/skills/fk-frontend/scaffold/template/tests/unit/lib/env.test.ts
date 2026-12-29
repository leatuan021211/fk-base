import { serverEnv } from "@/lib/env";

describe("serverEnv", () => {
  it("should parse the API base URL when it is valid", () => {
    expect(
      serverEnv({ API_BASE_URL: "http://localhost:8000", NODE_ENV: "test" } as NodeJS.ProcessEnv),
    ).toEqual({
      API_BASE_URL: "http://localhost:8000",
      NODE_ENV: "test",
    });
  });

  it.each([[{}], [{ API_BASE_URL: "not a url" }]])(
    "should fail closed naming the field when env is %j",
    (env) => {
      expect(() => serverEnv(env as NodeJS.ProcessEnv)).toThrow(
        /Invalid server environment: API_BASE_URL/,
      );
    },
  );

  it("should cache the result when reading process.env", () => {
    vi.stubEnv("API_BASE_URL", "http://api.internal");
    const first = serverEnv();
    vi.stubEnv("API_BASE_URL", "http://changed");
    expect(serverEnv()).toBe(first);
  });
});
