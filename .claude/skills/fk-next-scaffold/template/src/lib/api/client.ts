import "server-only";

import { headers } from "next/headers";
import { getLocale, getTranslations } from "next-intl/server";
import createClient from "openapi-fetch";

import { getSessionToken } from "@/lib/auth/session";
import { API_UNAVAILABLE_CODE, REQUEST_ID_HEADER, UNEXPECTED_RESPONSE_CODE } from "@/lib/constants";
import { serverEnv } from "@/lib/env";

import { callApi, type ApiResult } from "./call";
import { forwardContext } from "./middleware";
import type { paths } from "./schema";

export type BackendClient = ReturnType<typeof createClient<paths>>;

/**
 * The only way to reach the backend: server-side, typed from its OpenAPI schema, with the
 * user's language, trace id and session token attached. Use it from DAL modules only.
 */
export async function getApi() {
  const [token, locale, incoming, t] = await Promise.all([
    getSessionToken(),
    getLocale(),
    headers(),
    getTranslations("errors"),
  ]);
  const client = createClient<paths>({ baseUrl: serverEnv().API_BASE_URL });
  client.use(
    forwardContext({ locale, token, requestId: incoming.get(REQUEST_ID_HEADER) ?? undefined }),
  );
  const messages = {
    unavailable: t(API_UNAVAILABLE_CODE),
    unexpected: t(UNEXPECTED_RESPONSE_CODE),
  };
  return {
    client,
    call: <T>(run: (api: BackendClient) => Promise<ApiResult<T>>) =>
      callApi(() => run(client), messages),
  };
}
