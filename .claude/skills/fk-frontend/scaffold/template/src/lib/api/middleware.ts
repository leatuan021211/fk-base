import type { Middleware } from "openapi-fetch";

import {
  ACCEPT_LANGUAGE_HEADER,
  AUTHORIZATION_HEADER,
  BEARER_PREFIX,
  REQUEST_ID_HEADER,
} from "@/lib/constants";

export interface RequestContext {
  readonly locale: string;
  readonly token?: string;
  readonly requestId?: string;
}

/** Forward language, trace id and the session token to the backend. */
export function forwardContext(context: RequestContext): Middleware {
  return {
    onRequest({ request }) {
      request.headers.set(ACCEPT_LANGUAGE_HEADER, context.locale);
      if (context.requestId) request.headers.set(REQUEST_ID_HEADER, context.requestId);
      if (context.token)
        request.headers.set(AUTHORIZATION_HEADER, `${BEARER_PREFIX}${context.token}`);
      return request;
    },
  };
}
