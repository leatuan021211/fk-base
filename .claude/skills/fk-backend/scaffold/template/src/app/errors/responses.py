"""OpenAPI ``responses=`` for routes: lists every error code a route can return."""

from collections import defaultdict
from collections.abc import Iterator
from typing import Any, Final

from app.core.constants import JSON_MEDIA_TYPE, PROBLEM_JSON_MEDIA_TYPE
from app.errors.base import AppError
from app.errors.common import DatabaseUnavailableError, InternalServerError, InvalidRequestError
from app.errors.schemas import ProblemDetail

COMMON_ERRORS: Final[tuple[type[AppError], ...]] = (
    InvalidRequestError,
    DatabaseUnavailableError,
    InternalServerError,
)
CODE_LIST_SEPARATOR: Final = ", "
PROBLEM_SCHEMA_REF: Final = f"#/components/schemas/{ProblemDetail.__name__}"


def error_responses(*errors: type[AppError]) -> dict[int | str, dict[str, Any]]:
    codes_by_status: dict[int, set[str]] = defaultdict(set)
    for error in (*errors, *COMMON_ERRORS):
        codes_by_status[error.status.value].add(error.code)
    return {
        status: {"model": ProblemDetail, "description": CODE_LIST_SEPARATOR.join(sorted(codes))}
        for status, codes in sorted(codes_by_status.items())
    }


def _response_contents(schema: dict[str, Any]) -> Iterator[dict[str, Any]]:
    for path_item in schema.get("paths", {}).values():
        for operation in path_item.values():
            yield from (reply.get("content", {}) for reply in operation["responses"].values())


def document_problem_media_type(schema: dict[str, Any]) -> dict[str, Any]:
    """Document errors as ``application/problem+json``, the type the handlers really send.

    FastAPI lists every ``responses=`` model under the route's own media type (JSON).
    """
    for content in _response_contents(schema):
        documented = content.get(JSON_MEDIA_TYPE, {}).get("schema", {})
        if documented.get("$ref") == PROBLEM_SCHEMA_REF:
            content[PROBLEM_JSON_MEDIA_TYPE] = content.pop(JSON_MEDIA_TYPE)
    return schema
