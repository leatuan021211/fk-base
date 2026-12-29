import { callApi } from "@/lib/api/call";
import { ApiError, fieldErrorMap, fieldName, parseProblem } from "@/lib/api/errors";
import { forwardContext } from "@/lib/api/middleware";
import { INITIAL_FORM_STATE, readValues, toErrorState } from "@/lib/actions/form-state";

const MESSAGES = { unavailable: "Service unreachable", unexpected: "Unexpected" };
const PROBLEM = {
  type: "https://errors.example/product-name-taken",
  title: "Conflict",
  status: 409,
  code: "PRODUCT_NAME_TAKEN",
  detail: "A product with this name already exists.",
  trace_id: "trace-1",
  errors: [{ field: "body.name", code: "TEXT_TOO_LONG", message: "Too long" }],
};

function response(status: number): Response {
  return new Response(null, { status: status === 204 ? 204 : status });
}

describe("parseProblem", () => {
  it("should read code, detail, trace id and field errors when body is problem+json", () => {
    expect(parseProblem(PROBLEM, 409, { code: "X", detail: "x" })).toEqual({
      status: 409,
      code: "PRODUCT_NAME_TAKEN",
      detail: PROBLEM.detail,
      traceId: "trace-1",
      errors: PROBLEM.errors,
    });
  });

  it.each([[undefined], ["<html>"], [{ message: "no code" }]])(
    "should fall back when body is %j",
    (body) => {
      expect(
        parseProblem(body, 502, { code: "UNEXPECTED_RESPONSE", detail: "Unexpected" }),
      ).toEqual({
        status: 502,
        code: "UNEXPECTED_RESPONSE",
        detail: "Unexpected",
        errors: [],
      });
    },
  );

  it("should default errors to empty when the problem has none", () => {
    const parsed = parseProblem({ ...PROBLEM, errors: null, trace_id: null }, 409, {
      code: "X",
      detail: "x",
    });
    expect(parsed.errors).toEqual([]);
    expect(parsed.traceId).toBeUndefined();
  });
});

describe("fieldName and fieldErrorMap", () => {
  it.each([
    ["body.name", "name"],
    ["query.page", "page"],
    ["path.product_id", "product_id"],
    ["body.items.0.qty", "items.0.qty"],
    ["name", "name"],
  ])("should map %s -> %s when stripping the location", (field, expected) => {
    expect(fieldName(field)).toBe(expected);
  });

  it("should keep the first message per field when a field has several errors", () => {
    expect(
      fieldErrorMap([
        { field: "body.name", code: "A", message: "first" },
        { field: "body.name", code: "B", message: "second" },
        { field: "body.price", code: "C", message: "price" },
      ]),
    ).toEqual({ name: "first", price: "price" });
  });
});

describe("callApi", () => {
  it("should return data when the response is 2xx", async () => {
    await expect(
      callApi(async () => ({ data: { id: 1 }, response: response(200) }), MESSAGES),
    ).resolves.toEqual({ id: 1 });
  });

  it("should throw ApiError with backend code when the response is a problem", async () => {
    const failing = callApi(async () => ({ error: PROBLEM, response: response(409) }), MESSAGES);
    await expect(failing).rejects.toMatchObject({
      name: "ApiError",
      code: "PRODUCT_NAME_TAKEN",
      status: 409,
    });
  });

  it.each([[new TypeError("fetch failed")], [new DOMException("aborted", "AbortError")]])(
    "should throw API_UNAVAILABLE when the network fails with %s",
    async (error) => {
      const failing = callApi(async () => Promise.reject(error), MESSAGES);
      await expect(failing).rejects.toMatchObject({
        code: "API_UNAVAILABLE",
        status: 503,
        message: "Service unreachable",
      });
    },
  );

  it("should rethrow when the failure is not a network error", async () => {
    const bug = new RangeError("bug");
    await expect(callApi(async () => Promise.reject(bug), MESSAGES)).rejects.toBe(bug);
  });
});

describe("forwardContext", () => {
  async function headersAfter(context: Parameters<typeof forwardContext>[0]) {
    const middleware = forwardContext(context);
    const request = new Request("http://api.test/x");
    const result = await middleware.onRequest?.({ request } as never);
    return (result as Request).headers;
  }

  it("should send language, trace id and bearer token when all are known", async () => {
    const headers = await headersAfter({ locale: "vi", token: "t0k", requestId: "r1" });
    expect(headers.get("accept-language")).toBe("vi");
    expect(headers.get("x-request-id")).toBe("r1");
    expect(headers.get("authorization")).toBe("Bearer t0k");
  });

  it("should omit token and trace id when they are absent", async () => {
    const headers = await headersAfter({ locale: "en" });
    expect(headers.get("authorization")).toBeNull();
    expect(headers.get("x-request-id")).toBeNull();
  });
});

describe("form state", () => {
  it("should read only string values of the named fields when form data is mixed", () => {
    const data = new FormData();
    data.set("name", "Tea");
    data.set("file", new Blob(["x"]));
    expect(readValues(data, ["name", "file", "missing"])).toEqual({ name: "Tea" });
  });

  it("should map an ApiError to message and field errors when the action fails", () => {
    const error = new ApiError(parseProblem(PROBLEM, 409, { code: "X", detail: "x" }));
    expect(toErrorState(error, { name: "Tea" })).toEqual({
      status: "error",
      message: PROBLEM.detail,
      traceId: "trace-1",
      fieldErrors: { name: "Too long" },
      values: { name: "Tea" },
    });
  });

  it("should attach a business error to its field when the code is mapped", () => {
    const error = new ApiError(
      parseProblem({ ...PROBLEM, errors: [] }, 409, { code: "X", detail: "x" }),
    );
    expect(toErrorState(error, {}, { PRODUCT_NAME_TAKEN: "name" }).fieldErrors).toEqual({
      name: PROBLEM.detail,
    });
    expect(toErrorState(error, {}, { OTHER: "name" }).fieldErrors).toEqual({});
  });

  it("should rethrow when the error is not an ApiError", () => {
    expect(() => toErrorState(new Error("bug"), {})).toThrow("bug");
    expect(INITIAL_FORM_STATE.status).toBe("idle");
  });
});
