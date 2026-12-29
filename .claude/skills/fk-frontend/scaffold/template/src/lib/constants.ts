/** App-wide constants. Change values here, never at use sites. */

export const API_PREFIX = "/api/v1";
export const HEALTH_READY_PATH = "/health/ready";

export const REQUEST_ID_HEADER = "x-request-id";
export const ACCEPT_LANGUAGE_HEADER = "accept-language";
export const AUTHORIZATION_HEADER = "authorization";
export const BEARER_PREFIX = "Bearer ";
export const NONCE_HEADER = "x-nonce";
export const CSP_HEADER = "content-security-policy";
export const PROBLEM_JSON = "application/problem+json";

export const SESSION_COOKIE = "session";
export const SECONDS_PER_HOUR = 3600;
export const SESSION_TTL_HOURS = 8;
export const SESSION_MAX_AGE_SECONDS = SESSION_TTL_HOURS * SECONDS_PER_HOUR;
export const LOCALE_COOKIE = "NEXT_LOCALE";
export const LOCALE_COOKIE_MAX_AGE_SECONDS = 365 * 24 * SECONDS_PER_HOUR;

/** Paths that need a session. Proxy redirects optimistically; every DAL call and action still checks. */
export const PROTECTED_PATH_PREFIXES: readonly string[] = [];
export const LOGIN_PATH = "/login";
export const NEXT_PARAM = "next";

/** Visual marker after a required field label (the input itself carries `required`). */
export const REQUIRED_MARK = " *";

/** Time zone for dates rendered on the server and the client (avoids hydration mismatches). */
export const DEFAULT_TIME_ZONE = "Asia/Ho_Chi_Minh";

export const FIRST_PAGE = 1;
export const DEFAULT_PAGE_SIZE = 20;
export const MAX_PAGE_SIZE = 100;

/** HTTP statuses the UI branches on. */
export const HTTP_NO_CONTENT = 204;
export const HTTP_NOT_FOUND = 404;
export const HTTP_UNPROCESSABLE = 422;
export const HTTP_SERVICE_UNAVAILABLE = 503;

/** Error codes the frontend itself produces (backend codes come from its problem+json). */
export const API_UNAVAILABLE_CODE = "API_UNAVAILABLE";
export const UNEXPECTED_RESPONSE_CODE = "UNEXPECTED_RESPONSE";

/** Location prefixes the backend puts on field names (e.g. "body.name"). */
export const FIELD_LOCATION_PREFIXES: readonly string[] = ["body.", "query.", "path.", "header."];
