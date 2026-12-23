import "server-only";

import { HEALTH_READY_PATH } from "@/lib/constants";

import { getApi } from "./client";
import { ApiError } from "./errors";

export type ApiStatus =
  | { readonly ok: true }
  | { readonly ok: false; readonly detail: string; readonly traceId?: string };

/** Readiness of the backend, for the home page status line. */
export async function getApiStatus(): Promise<ApiStatus> {
  const { call } = await getApi();
  try {
    await call((api) => api.GET(HEALTH_READY_PATH));
    return { ok: true };
  } catch (error) {
    if (error instanceof ApiError)
      return { ok: false, detail: error.problem.detail, traceId: error.problem.traceId };
    throw error;
  }
}
