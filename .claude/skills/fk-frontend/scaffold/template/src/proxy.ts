import { NextResponse, type NextRequest } from "next/server";

import {
  CSP_HEADER,
  LOGIN_PATH,
  NEXT_PARAM,
  NONCE_HEADER,
  PROTECTED_PATH_PREFIXES,
  REQUEST_ID_HEADER,
  SESSION_COOKIE,
} from "@/lib/constants";
import { buildCsp, createNonce, isProtectedPath } from "@/lib/security/csp";
import { resolveRequestId } from "@/lib/security/request-id";

/**
 * Network boundary: CSP nonce, request id (validated, forwarded to the API and echoed back),
 * and an *optimistic* auth redirect.
 * Never the only check: the DAL and every Server Action authorise again (CVE-2025-29927).
 */
export function proxy(request: NextRequest) {
  const { pathname, search } = request.nextUrl;
  if (isProtectedPath(pathname, PROTECTED_PATH_PREFIXES) && !request.cookies.has(SESSION_COOKIE)) {
    const login = new URL(LOGIN_PATH, request.url);
    login.searchParams.set(NEXT_PARAM, `${pathname}${search}`);
    return NextResponse.redirect(login);
  }

  const nonce = createNonce();
  const csp = buildCsp(nonce, process.env.NODE_ENV === "development");
  const requestHeaders = new Headers(request.headers);
  requestHeaders.set(NONCE_HEADER, nonce);
  requestHeaders.set(CSP_HEADER, csp);
  const requestId = resolveRequestId(request.headers.get(REQUEST_ID_HEADER));
  requestHeaders.set(REQUEST_ID_HEADER, requestId);

  const response = NextResponse.next({ request: { headers: requestHeaders } });
  response.headers.set(CSP_HEADER, csp);
  response.headers.set(REQUEST_ID_HEADER, requestId);
  return response;
}

export const config = {
  matcher: [
    {
      source: "/((?!api|_next/static|_next/image|favicon.ico).*)",
      missing: [
        { type: "header", key: "next-router-prefetch" },
        { type: "header", key: "purpose", value: "prefetch" },
      ],
    },
  ],
};
