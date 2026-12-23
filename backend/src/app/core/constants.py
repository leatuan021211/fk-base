"""Application-wide constants. Code elsewhere imports names from here; no literals."""

from typing import Final

API_V1_PREFIX: Final = "/api/v1"
HEALTH_PREFIX: Final = "/health"
HEALTH_TAG: Final = "health"
DOCS_URL: Final = "/docs"
OPENAPI_URL: Final = "/openapi.json"

REQUEST_ID_HEADER: Final = "X-Request-ID"
REQUEST_ID_PATTERN: Final = r"^[A-Za-z0-9\-]{8,64}$"
ACCEPT_LANGUAGE_HEADER: Final = "accept-language"
CONTENT_LANGUAGE_HEADER: Final = "Content-Language"
JSON_MEDIA_TYPE: Final = "application/json"
PROBLEM_JSON_MEDIA_TYPE: Final = "application/problem+json"
TRACE_ID_STATE_KEY: Final = "trace_id"

# OWASP REST Security Cheat Sheet: headers every API response carries unless a route sets them.
SECURITY_HEADERS: Final[tuple[tuple[str, str], ...]] = (
    ("X-Content-Type-Options", "nosniff"),
    ("X-Frame-Options", "DENY"),
    ("Content-Security-Policy", "frame-ancestors 'none'"),
    ("Referrer-Policy", "no-referrer"),
    ("Cache-Control", "no-store"),
)
HSTS_HEADER: Final = "Strict-Transport-Security"
HSTS_VALUE: Final = "max-age=31536000; includeSubDomains"

FIRST_PAGE: Final = 1
MAX_PAGE: Final = 100_000  # a deeper offset is slow, and past bigint PostgreSQL fails with a 500
MIN_PAGE_SIZE: Final = 1
DEFAULT_PAGE_SIZE: Final = 20
MAX_PAGE_SIZE: Final = 100

READINESS_QUERY: Final = "SELECT 1"
LOG_FORMAT: Final = "%(asctime)s %(levelname)s %(name)s trace_id=%(trace_id)s %(message)s"
NO_TRACE_ID: Final = "-"
