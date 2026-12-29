/** Same rule as the backend (REQUEST_ID_PATTERN): reuse a caller's id only when it is safe to echo. */
const REQUEST_ID_PATTERN = /^[A-Za-z0-9-]{8,64}$/;

export function resolveRequestId(incoming: string | null): string {
  return incoming && REQUEST_ID_PATTERN.test(incoming) ? incoming : crypto.randomUUID();
}
