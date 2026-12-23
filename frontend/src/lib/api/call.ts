import {
  API_UNAVAILABLE_CODE,
  HTTP_SERVICE_UNAVAILABLE,
  UNEXPECTED_RESPONSE_CODE,
} from "@/lib/constants";

import { ApiError, parseProblem } from "./errors";

/** The shape every openapi-fetch method returns. */
export interface ApiResult<T> {
  data?: T;
  error?: unknown;
  response: Response;
}

export interface FallbackMessages {
  readonly unavailable: string;
  readonly unexpected: string;
}

/**
 * Run one backend call. Returns the data on 2xx; otherwise throws ApiError carrying the
 * backend's code, localised detail and field errors. Network failures become API_UNAVAILABLE.
 */
export async function callApi<T>(
  run: () => Promise<ApiResult<T>>,
  messages: FallbackMessages,
): Promise<T> {
  let result: ApiResult<T>;
  try {
    result = await run();
  } catch (error) {
    if (
      error instanceof TypeError ||
      (error instanceof DOMException && error.name === "AbortError")
    ) {
      throw new ApiError({
        status: HTTP_SERVICE_UNAVAILABLE,
        code: API_UNAVAILABLE_CODE,
        detail: messages.unavailable,
        errors: [],
      });
    }
    throw error;
  }
  if (result.response.ok) return result.data as T;
  throw new ApiError(
    parseProblem(result.error, result.response.status, {
      code: UNEXPECTED_RESPONSE_CODE,
      detail: messages.unexpected,
    }),
  );
}
