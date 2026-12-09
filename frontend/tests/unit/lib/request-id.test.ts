import { resolveRequestId } from "@/lib/security/request-id";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/;

describe("resolveRequestId", () => {
  it("should reuse the caller's id when it is safe to echo", () => {
    expect(resolveRequestId("abcd-1234-efgh")).toBe("abcd-1234-efgh");
  });

  it.each([null, "", "short", "has spaces in it", "x".repeat(65), "evil\r\nset-cookie: a=b"])(
    "should generate a new id when the incoming value is %j",
    (incoming) => {
      expect(resolveRequestId(incoming)).toMatch(UUID);
    },
  );
});
